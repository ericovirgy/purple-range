# 🧪 Lab Guide — Purple Range

Guia de autoaprendizagem para o capstone. Objetivo: dominares o ciclo Purple
Team e saberes explicar cada peça numa entrevista.

## Módulo 0 — Corre o exercício completo (10 min)
```bash
./run-lab.sh
```
Lê os dois relatórios em `reports/`. Repara na diferença de linguagem entre o
executivo (risco de negócio) e o técnico (cronologia, técnicas).

## Módulo 1 — Perspetiva Red (30 min)
- Lê `attacker/attack_chain.py`. Cada fase mapeia a uma técnica MITRE.
- **Exercício:** adiciona uma nova fase — enumeração de utilizadores (tenta
  vários `username` em vez de passwords). Que técnica MITRE seria? (T1589)
- **Pergunta:** porque introduzimos `DELAY` entre pedidos?

## Módulo 2 — Perspetiva Blue (40 min)
- Lê `detector/rules.py`. O `RuleEngine` é stateful (conta falhas por IP).
- **Exercício:** implementa deteção de **T1041 (exfiltração)** — alerta se um
  IP fizer > N pedidos a `/files` numa janela curta.
- **Pergunta:** qual o risco de um limiar (threshold) demasiado baixo? (falsos
  positivos → fadiga de alertas).

## Módulo 3 — Reporting (20 min)
- Lê `reports/generate_reports.py`.
- **Exercício:** adiciona ao relatório executivo uma secção "Tempo até deteção"
  (diferença entre o primeiro evento e o primeiro alerta).

## Módulo 4 — Upgrade para SIEM completo (avançado, 90 min)
O detetor caseiro prova o conceito. Para um portfólio ainda mais forte:
- [ ] Substituir/complementar o `detector` por **Wazuh** (single-node docker).
      Enviar `victim.log` via agente e escrever as mesmas regras em Wazuh.
      > [VERIFICAR] usar a docker-compose oficial do repositório `wazuh/wazuh-docker`
      > e fixar uma versão estável.
- [ ] Correr **Atomic Red Team** (redcanary) num container para TTPs mais ricas.
- [ ] Encaminhar alertas para o Elastic Stack e construir um dashboard Kibana.

## Módulo 5 — Fecho: playbook de resposta (30 min)
- Escreve um `INCIDENT-PLAYBOOK.md`: passos de contenção para cada técnica
  detetada. Isto demonstra maturidade de GRC/gestão de incidentes.

## Ligação ao bootcamp
Este capstone integra **tudo**: redes, ofensiva, defensiva/SIEM, Python,
Docker, MITRE ATT&CK, e comunicação executiva — a ponte entre a técnica e a
governança que define o meu posicionamento profissional.
