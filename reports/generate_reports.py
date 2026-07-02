"""
generate_reports.py — Gera relatório executivo (CISO) e técnico a partir dos
alertas produzidos pelo detetor (logs/alerts.jsonl).

Uso:
  python3 reports/generate_reports.py [--alerts logs/alerts.jsonl] [--outdir reports]
"""
from __future__ import annotations

import argparse
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

SEV_WEIGHT = {"critical": 10, "high": 7, "medium": 4, "low": 1}


def load_alerts(path: str) -> list[dict]:
    p = Path(path)
    if not p.exists():
        return []
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]


def executive_report(alerts: list[dict]) -> str:
    """Relatório de 1 página para um CISO: risco, impacto, recomendações."""
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    sev_counts = Counter(a["severity"] for a in alerts)
    risk = sum(SEV_WEIGHT.get(a["severity"], 0) for a in alerts)
    has_critical = sev_counts.get("critical", 0) > 0
    verdict = ("COMPROMETIDO — acesso obtido" if has_critical
               else "TENTATIVAS DETETADAS — sem compromisso confirmado")

    techniques = sorted({(a["technique"], a["name"]) for a in alerts})

    lines = [
        "# 🛡️ Relatório Executivo — Exercício Purple Team",
        f"_Gerado em {ts} · Ambiente de laboratório controlado_",
        "",
        "## Sumário para a Gestão",
        "",
        f"Durante o exercício foram detetadas **{len(alerts)} atividades suspeitas** "
        f"originadas de um atacante simulado. Veredito: **{verdict}**.",
        "",
        "| Indicador | Valor |",
        "|-----------|-------|",
        f"| Alertas totais | {len(alerts)} |",
        f"| Alertas críticos | {sev_counts.get('critical', 0)} |",
        f"| Alertas altos | {sev_counts.get('high', 0)} |",
        f"| Índice de risco | {risk} |",
        f"| Técnicas MITRE observadas | {len(techniques)} |",
        "",
        "## Impacto no Negócio",
        "",
    ]
    if has_critical:
        lines += [
            "Um atacante conseguiu **autenticar-se com sucesso** após um ataque de "
            "força bruta, indicando credenciais fracas e ausência de bloqueio de conta. "
            "Numa aplicação real, isto significaria acesso não autorizado a dados.",
        ]
    else:
        lines += [
            "As tentativas foram detetadas nas fases iniciais (reconhecimento/acesso), "
            "sem compromisso confirmado. A capacidade de deteção funcionou.",
        ]

    lines += [
        "",
        "## Recomendações Prioritárias",
        "",
        "1. **Impor MFA** e bloqueio de conta após tentativas falhadas (mitiga T1110).",
        "2. **Política de palavras-passe fortes** e rotação de credenciais.",
        "3. **WAF + rate limiting** para travar enumeração e path traversal (T1595, T1083).",
        "4. **Manter e afinar a deteção** — os alertas dispararam; formalizar o playbook de resposta.",
        "",
        "> Detalhe técnico completo no relatório técnico anexo (`technical-report.md`).",
    ]
    return "\n".join(lines)


def technical_report(alerts: list[dict]) -> str:
    """Relatório detalhado para a equipa de segurança."""
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lines = [
        "# 🔬 Relatório Técnico — Purple Team Range",
        f"_Gerado em {ts}_",
        "",
        "## Metodologia",
        "",
        "Cadeia de ataque automatizada (container `attacker`) contra o serviço-vítima, "
        "com deteção em tempo real (container `detector`) e mapeamento a MITRE ATT&CK.",
        "",
        "## Cronologia de Deteções",
        "",
        "| # | Timestamp | Técnica | Nome | Tática | Sev. | IP origem | Detalhe |",
        "|---|-----------|---------|------|--------|------|-----------|---------|",
    ]
    for i, a in enumerate(alerts, 1):
        lines.append(
            f"| {i} | {a.get('ts','')} | `{a['technique']}` | {a['name']} | "
            f"{a['tactic']} | {a['severity'].upper()} | `{a['src_ip']}` | {a['detail']} |")

    # secção por técnica
    lines += ["", "## Análise por Técnica (Purple mapping)", ""]
    seen = {}
    for a in alerts:
        seen.setdefault(a["technique"], a)
    for tech, a in sorted(seen.items()):
        lines += [
            f"### {tech} — {a['name']} ({a['tactic']})",
            f"- **Como foi executado (Red):** ver `attacker/attack_chain.py`",
            f"- **Como foi detetado (Blue):** ver `detector/rules.py`",
            f"- **Evidência:** {a['detail']}",
            "",
        ]
    lines += [
        "## Recomendações de Deteção (afinamento)",
        "",
        "- Reduzir a janela do limiar de brute force e adicionar correlação temporal.",
        "- A deteção de exfiltração (T1041) está ativa; afinar limiar de volume conforme baseline.",
        "- Encaminhar `alerts.jsonl` para um SIEM completo (Wazuh/ELK) — ver lab-guide.",
    ]
    return "\n".join(lines)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--alerts", default="logs/alerts.jsonl")
    ap.add_argument("--outdir", default="reports")
    args = ap.parse_args()

    alerts = load_alerts(args.alerts)
    Path(args.outdir).mkdir(parents=True, exist_ok=True)

    Path(f"{args.outdir}/executive-report.md").write_text(
        executive_report(alerts), encoding="utf-8")
    Path(f"{args.outdir}/technical-report.md").write_text(
        technical_report(alerts), encoding="utf-8")

    print(f"[+] {len(alerts)} alertas processados.")
    print(f"[+] {args.outdir}/executive-report.md")
    print(f"[+] {args.outdir}/technical-report.md")


if __name__ == "__main__":
    main()
