# 🟣 Purple Range — Capstone Purple Team Lab

> Simulação **ataque + defesa** num único comando: um atacante automatizado corre uma cadeia de TTPs contra um serviço-vítima, um SIEM leve deteta em tempo real e mapeia tudo a **MITRE ATT&CK**, culminando em **relatório executivo (CISO)** e **relatório técnico**.

![Python](https://img.shields.io/badge/python-3.12+-blue) ![Docker](https://img.shields.io/badge/docker-compose-2496ED) ![MITRE](https://img.shields.io/badge/MITRE-ATT%26CK-red) ![License](https://img.shields.io/badge/license-MIT-green)

## 🎯 Objetivo

Demonstrar o ciclo completo de **Purple Teaming** de forma reprodutível e ética:
Red (ataque) ↔ Blue (deteção) ↔ Reporting (comunicação a stakeholders).

Sem malware real, sem alvos externos — tudo em containers numa rede isolada.

## 🧩 Componentes

| Serviço | Papel | Técnicas |
|---------|-------|----------|
| `victim` | App fraca que regista eventos estruturados | — |
| `attacker` | Cadeia de ataque automatizada (Red) | T1595, T1110, T1083, T1041 |
| `detector` | SIEM leve: tail de logs + regras (Blue) | deteção → MITRE |
| `reports/` | Gera relatório executivo + técnico | — |

## 💡 Why this project?

O bootcamp da Ironhack cobriu ofensiva (Kali, Metasploit) **e** defensiva (SIEM, análise de logs) em silos. Este capstone **une as duas disciplinas** — que é exatamente o que um exercício Purple Team faz na vida real. E acrescenta a camada que me distingue: traduzir um incidente técnico num relatório que um CISO consegue ler e sobre o qual consegue decidir. É a peça que liga a componente técnica ao meu percurso em governança e risco.

## 📋 Pré-requisitos
- Docker + Docker Compose
- Python 3.12+ (para o gerador de relatórios)

## 🚀 Execução (um comando)

```bash
./run-lab.sh
```

Isto sobe o range, executa o ataque, e gera os relatórios em `reports/`.

### Passo a passo (manual)
```bash
docker compose up -d --build victim detector   # sobe defesa
docker compose up --build attacker             # executa ataque
python3 reports/generate_reports.py            # gera relatórios
docker compose down                            # limpa
```

Observa os alertas em tempo real:
```bash
docker compose logs -f detector
```

## 📊 Output esperado

```
🔵 ALERTA [T1595] Active Scanning (Reconnaissance) de 172.20.0.5 — 4 endpoints distintos
🟠 ALERTA [T1110] Brute Force (Credential Access) de 172.20.0.5 — 4 falhas de autenticação
🔴 ALERTA [T1110] Brute Force (bem-sucedido) de 172.20.0.5 — login após 5 falhas
🟠 ALERTA [T1083] File and Directory Discovery (Discovery) de 172.20.0.5 — path traversal
```

Relatórios de exemplo já incluídos:
- 📄 [`reports/executive-report.md`](reports/executive-report.md)
- 📄 [`reports/technical-report.md`](reports/technical-report.md)

## 🗺️ Diagramas
- Topologia: [`docs/diagrams/network.md`](docs/diagrams/network.md)
- Fluxo ataque/deteção: [`docs/diagrams/attack-flow.md`](docs/diagrams/attack-flow.md)
- Mapeamento MITRE: [`detection/mitre-mapping.yaml`](detection/mitre-mapping.yaml)

## ⚠️ Ética & Segurança
- 🔒 Rede Docker isolada; nada é exposto para fora da máquina.
- 🚫 Zero malware — as "explorações" são pedidos HTTP contra o próprio lab.
- ✅ Path traversal é **bloqueado** pela vítima (só registado, nunca servido).

## 🧠 Autoaprendizagem
Ver [`lab-guide.md`](lab-guide.md) — inclui o caminho de upgrade para um SIEM completo (Wazuh/ELK) e Atomic Red Team.

## 📜 Licença
MIT — ver [LICENSE](LICENSE).
