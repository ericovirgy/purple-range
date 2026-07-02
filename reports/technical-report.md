# 🔬 Relatório Técnico — Purple Team Range
_Gerado em 2026-07-02 07:37 UTC_

## Metodologia

Cadeia de ataque automatizada (container `attacker`) contra o serviço-vítima, com deteção em tempo real (container `detector`) e mapeamento a MITRE ATT&CK.

## Cronologia de Deteções

| # | Timestamp | Técnica | Nome | Tática | Sev. | IP origem | Detalhe |
|---|-----------|---------|------|--------|------|-----------|---------|
| 1 | 2026-07-02T10:15:03Z | `T1595` | Active Scanning | Reconnaissance | LOW | `172.20.0.5` | 4 endpoints distintos acedidos |
| 2 | 2026-07-02T10:15:13Z | `T1110` | Brute Force | Credential Access | HIGH | `172.20.0.5` | 4 falhas de autenticação |
| 3 | 2026-07-02T10:15:16Z | `T1110` | Brute Force (bem-sucedido) | Credential Access | CRITICAL | `172.20.0.5` | login com sucesso após 5 falhas |
| 4 | 2026-07-02T10:15:20Z | `T1083` | File and Directory Discovery | Discovery | HIGH | `172.20.0.5` | path traversal: ../../etc/passwd |

## Análise por Técnica (Purple mapping)

### T1083 — File and Directory Discovery (Discovery)
- **Como foi executado (Red):** ver `attacker/attack_chain.py`
- **Como foi detetado (Blue):** ver `detector/rules.py`
- **Evidência:** path traversal: ../../etc/passwd

### T1110 — Brute Force (Credential Access)
- **Como foi executado (Red):** ver `attacker/attack_chain.py`
- **Como foi detetado (Blue):** ver `detector/rules.py`
- **Evidência:** 4 falhas de autenticação

### T1595 — Active Scanning (Reconnaissance)
- **Como foi executado (Red):** ver `attacker/attack_chain.py`
- **Como foi detetado (Blue):** ver `detector/rules.py`
- **Evidência:** 4 endpoints distintos acedidos

## Recomendações de Deteção (afinamento)

- Reduzir a janela do limiar de brute force e adicionar correlação temporal.
- Adicionar deteção de exfiltração (T1041) por volume de tráfego de saída.
- Encaminhar `alerts.jsonl` para um SIEM completo (Wazuh/ELK) — ver lab-guide.