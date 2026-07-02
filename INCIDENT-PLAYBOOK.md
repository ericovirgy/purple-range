# 🚨 Incident Playbook — Purple Range

> **Objetivo:** passos de contenção imediata para cada técnica MITRE ATT&CK
> detetada pelo Purple Range. Adaptável a ambientes reais.
> _Última atualização: 2026-07-02_

---

## T1595 — Active Scanning (Reconnaissance)

**Severidade:** Low | **Tática:** Reconnaissance | **Detetor:** `rules.py` ≥4 endpoints

### Sinais
- Múltiplos endpoints (/, /admin, /files, /login, /backup, /api) acedidos
  pelo mesmo IP em curto espaço de tempo.
- User-Agent atípico ou headers de scripting (httpx/Python).

### Contenção (0–15 min)
| Prioridade | Ação | Comando exemplo |
|-----------|------|-----------------|
| 🔴 P0 | Bloquear IP na firewall/WAF | `iptables -A INPUT -s <IP> -j DROP` |
| 🟠 P1 | Ativar rate limiting no reverse proxy | Nginx: `limit_req_zone $binary_remote_addr zone=scan:10m rate=1r/s` |
| 🟡 P2 | Registar o IP em threat intel interna | MISP / lista de bloqueio |

### Logs a preservar
- `logs/victim.log` — eventos `http_request`, `file_access`, `auth_attempt`
- `logs/alerts.jsonl` — alerta T1595
- Logs do reverse proxy / WAF

### Pós-incidente
- Analisar se a enumeração revelou endpoints sensíveis.
- Rever regras de firewall para endpoints administrativos.
- Confirmar que `/backup` e `/api` não expõem dados sem autenticação.

---

## T1110 — Brute Force (Credential Access)

**Severidade:** High / Critical | **Tática:** Credential Access | **Detetor:** `rules.py` ≥4 falhas

### Sinais
- Múltiplos POSTs a `/login` com mesmo user e passwords diferentes.
- **Crítico:** login bem-sucedido após falhas → credencial comprometida.

### Contenção (0–15 min)

#### Cenário A: Falhas repetidas (severidade high — sem sucesso)
| Prioridade | Ação | Comando exemplo |
|-----------|------|-----------------|
| 🔴 P0 | Bloquear IP atacante | `iptables -A INPUT -s <IP> -j DROP` |
| 🟠 P1 | Bloqueio temporário da conta (fail2ban) | `fail2ban-client set <jail> banip <IP>` |
| 🟡 P2 | Notificar equipa de segurança | Slack / email / ticket |

#### Cenário B: Login bem-sucedido (severidade critical — COMPROMISSO)
| Prioridade | Ação | Detalhe |
|-----------|------|---------|
| 🔴 P0 | **Revogar sessão/token imediatamente** | Invalidar token `demo-session-token` |
| 🔴 P0 | **Alterar password da conta `admin`** | `passwd admin` ou via API |
| 🔴 P0 | Isolar o container/serviço da rede | `docker network disconnect range pr-victim` |
| 🟠 P1 | Auditar ações pós-compromisso | Ver `victim.log` para eventos após o login |
| 🟠 P1 | Verificar exfiltração de dados | Procurar T1041 nos alertas seguintes |
| 🟡 P2 | Reportar à gestão (modelo `executive-report.md`) | Veredito: COMPROMETIDO |

### Logs a preservar
- `logs/victim.log` — todos os `auth_attempt` (sucesso e falha)
- `logs/alerts.jsonl` — alertas T1110
- Timestamps de login bem-sucedido para análise forense

### Pós-incidente
- Implementar MFA para todos os utilizadores.
- Auditoria de passwords: verificar se outras contas usam credenciais fracas.
- Rever política de lockout: após N falhas, bloquear conta por M minutos.

---

## T1083 — File and Directory Discovery (Discovery)

**Severidade:** High | **Tática:** Discovery | **Detetor:** `rules.py` (padrão de traversal)

### Sinais
- Parâmetro `name` no endpoint `/files` contém `../`, `/etc/passwd`,
  `%2e%2e`, ou `..%2f`.
- Vários ficheiros sensíveis enumerados sequencialmente.

### Contenção (0–15 min)
| Prioridade | Ação | Comando exemplo |
|-----------|------|-----------------|
| 🔴 P0 | Bloquear IP atacante | `iptables -A INPUT -s <IP> -j DROP` |
| 🟠 P1 | Forçar WAF rule de path traversal | ModSecurity: regra 950110 |
| 🟡 P2 | Auditoria: verificar se outros paths foram acedidos | `grep "file_access" logs/victim.log` |

### Logs a preservar
- `logs/victim.log` — eventos `file_access` com `traversal_attempt: true`
- `logs/alerts.jsonl` — alerta T1083
- WAF logs (se disponível)

### Pós-incidente
- Validar `input sanitization` no endpoint `/files`.
- Implementar path canonicalization antes de validação.
- Adicionar regra WAF permanente para padrões de traversal.

---

## T1041 — Exfiltration Over C2 Channel (Exfiltration)

**Severidade:** High | **Tática:** Exfiltration | **Detetor:** `rules.py` ≥4 acessos/2s mesmo ficheiro

### Sinais
- Múltiplos GETs ao mesmo ficheiro (ex: `data.csv`) em janela curta.
- Volume anómalo de tráfego de saída para um IP externo.
- Padrão repetitivo: mesmo endpoint, mesmo parâmetro, intervalos regulares.

### Contenção (0–15 min)
| Prioridade | Ação | Comando exemplo |
|-----------|------|-----------------|
| 🔴 P0 | **Isolar container/serviço da rede** | `docker network disconnect range pr-victim` |
| 🔴 P0 | Bloquear egress para IP suspeito | `iptables -A OUTPUT -d <IP> -j DROP` |
| 🟠 P1 | Identificar dados exfiltrados | Ver `requested` em `file_access` pós-compromisso |
| 🟠 P1 | Capturar tráfego residual para análise | `tcpdump -i eth0 -w exfil.pcap host <IP>` |
| 🟡 P2 | Notificar DPO se dados pessoais envolvidos | RGPD: notificação em 72h |

### Logs a preservar
- `logs/victim.log` — todos os `file_access` do IP atacante
- `logs/alerts.jsonl` — alerta T1041
- PCAP do tráfego (se capturado)
- Logs de firewall (egress)

### Pós-incidente
- Mapear que dados foram potencialmente extraídos.
- Implementar DLP (Data Loss Prevention) na camada de aplicação.
- Rever regras de egress: restringir saída por IP/porta/destino.

---

## Resumo Rápido (Cartão de Bolso)

| Técnica | Gatilho | Ação Imediata |
|---------|--------|---------------|
| **T1595** | ≥4 endpoints | Bloquear IP + rate limiting |
| **T1110** | ≥4 falhas auth | Bloquear IP + lockout conta |
| **T1110 (crit)** | Login após falhas | 🔴 Revogar sessão, mudar password, isolar |
| **T1083** | Path traversal | Bloquear IP + WAF rule |
| **T1041** | ≥4 acessos/2s | 🔴 Isolar rede, bloquear egress |

> 🔴 = ação crítica imediata | 🟠 = urgente (<15 min) | 🟡 = importante (<1h)
