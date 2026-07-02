"""
detector/detect.py — SIEM leve: faz tail do log da vítima e aplica o RuleEngine.

Escreve os alertas em /logs/alerts.jsonl (uma linha JSON por alerta) e imprime-os.
Corre continuamente; o gerador de relatórios lê o alerts.jsonl no fim.
"""
from __future__ import annotations

import json
import os
import time
from dataclasses import asdict
from pathlib import Path

from rules import RuleEngine

LOG_PATH = os.getenv("LOG_PATH", "/logs/victim.log")
ALERTS_PATH = os.getenv("ALERTS_PATH", "/logs/alerts.jsonl")

SEV_ICON = {"critical": "🔴", "high": "🟠", "medium": "🟡", "low": "🔵"}


def follow(path: str):
    """Gerador que faz tail -f de um ficheiro (espera se ainda não existe)."""
    while not Path(path).exists():
        time.sleep(1)
    with open(path, "r", encoding="utf-8") as fh:
        fh.seek(0, os.SEEK_END)   # começar no fim; só eventos novos
        while True:
            line = fh.readline()
            if not line:
                time.sleep(0.4)
                continue
            yield line.strip()


def write_alert(alert_dict: dict) -> None:
    Path(ALERTS_PATH).parent.mkdir(parents=True, exist_ok=True)
    with open(ALERTS_PATH, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(alert_dict, ensure_ascii=False) + "\n")


def main() -> None:
    engine = RuleEngine()
    print(f"[detector] a monitorizar {LOG_PATH} ...")
    for line in follow(LOG_PATH):
        if not line:
            continue
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        for alert in engine.process(event):
            d = asdict(alert)
            icon = SEV_ICON.get(alert.severity, "⚪")
            print(f"{icon} ALERTA [{alert.technique}] {alert.name} "
                  f"({alert.tactic}) de {alert.src_ip} — {alert.detail}")
            write_alert(d)


if __name__ == "__main__":
    main()
