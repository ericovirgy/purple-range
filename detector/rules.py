"""
detector/rules.py — Motor de deteção (Blue Team).

Recebe eventos estruturados da vítima e produz alertas mapeados a MITRE ATT&CK.
A lógica é stateful (ex: contar falhas de auth por IP numa janela de tempo).

Desenhado para ser testável: RuleEngine.process(event) -> list[Alert].
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime


# limiares (thresholds) — ajustáveis
BRUTE_FORCE_THRESHOLD = 4        # nº de falhas antes de alertar
RECON_ENDPOINT_THRESHOLD = 4     # nº de endpoints distintos = scanning
EXFIL_THRESHOLD = 4              # nº de acessos ao mesmo ficheiro na janela
EXFIL_WINDOW = 2.0               # segundos (janela de tempo para considerar exfil)


@dataclass
class Alert:
    technique: str          # ex: "T1110"
    name: str               # ex: "Brute Force"
    tactic: str             # ex: "Credential Access"
    severity: str           # critical/high/medium/low
    src_ip: str
    detail: str
    ts: str = ""


@dataclass
class RuleEngine:
    """Mantém estado por IP e avalia regras a cada evento."""
    failed_auth: dict[str, int] = field(default_factory=lambda: defaultdict(int))
    endpoints_seen: dict[str, set] = field(default_factory=lambda: defaultdict(set))
    brute_alerted: set = field(default_factory=set)
    recon_alerted: set = field(default_factory=set)
    exfil_alerted: set = field(default_factory=set)
    file_access_history: dict = field(default_factory=lambda: defaultdict(lambda: defaultdict(list)))

    def process(self, ev: dict) -> list[Alert]:
        ip = ev.get("src_ip", "unknown")
        ts = ev.get("ts", datetime.utcnow().isoformat())
        alerts: list[Alert] = []

        event_type = ev.get("event")

        # --- T1595: Active Scanning (muitos endpoints distintos) ---
        if event_type in ("http_request", "file_access", "auth_attempt"):
            path = ev.get("path", "")
            if path:
                self.endpoints_seen[ip].add(path)
            if (len(self.endpoints_seen[ip]) >= RECON_ENDPOINT_THRESHOLD
                    and ip not in self.recon_alerted):
                self.recon_alerted.add(ip)
                alerts.append(Alert(
                    "T1595", "Active Scanning", "Reconnaissance", "low", ip, ts=ts,
                    detail=f"{len(self.endpoints_seen[ip])} endpoints distintos acedidos"))

        # --- T1110: Brute Force (falhas repetidas de auth) ---
        if event_type == "auth_attempt":
            if not ev.get("success", False):
                self.failed_auth[ip] += 1
                if (self.failed_auth[ip] >= BRUTE_FORCE_THRESHOLD
                        and ip not in self.brute_alerted):
                    self.brute_alerted.add(ip)
                    alerts.append(Alert(
                        "T1110", "Brute Force", "Credential Access", "high", ip, ts=ts,
                        detail=f"{self.failed_auth[ip]} falhas de autenticação"))
            else:
                # login com sucesso após muitas falhas = brute force bem-sucedido
                if self.failed_auth[ip] >= BRUTE_FORCE_THRESHOLD:
                    alerts.append(Alert(
                        "T1110", "Brute Force (bem-sucedido)", "Credential Access",
                        "critical", ip, ts=ts,
                        detail=f"login com sucesso após {self.failed_auth[ip]} falhas"))

        # --- T1083: File/Directory Discovery (path traversal) ---
        if event_type == "file_access" and ev.get("traversal_attempt"):
            alerts.append(Alert(
                "T1083", "File and Directory Discovery", "Discovery", "high", ip, ts=ts,
                detail=f"path traversal: {ev.get('requested', '?')}"))

        # --- T1041: Exfiltration (múltiplos acessos ao mesmo ficheiro) ---
        # NOTA: usa o relógio do detector (não o ts do evento) para a janela
        # deslizante. Em single-host Docker o clock skew é negligenciável.
        if event_type == "file_access":
            filename = ev.get("requested", "")
            if filename:
                now = datetime.utcnow().timestamp()
                self.file_access_history[ip][filename].append(now)
                cutoff = now - EXFIL_WINDOW
                self.file_access_history[ip][filename] = [
                    t for t in self.file_access_history[ip][filename] if t > cutoff
                ]
                count = len(self.file_access_history[ip][filename])
                if count >= EXFIL_THRESHOLD and (ip, filename) not in self.exfil_alerted:
                    self.exfil_alerted.add((ip, filename))
                    alerts.append(Alert(
                        "T1041", "Exfiltration Over C2 Channel", "Exfiltration", "high", ip, ts=ts,
                        detail=f"acesso repetido a '{filename}' ({count}x em {EXFIL_WINDOW:.0f}s) — possível exfiltração"
                    ))

        return alerts
