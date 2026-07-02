# Fluxo de Ataque & Deteção (Purple)

```mermaid
sequenceDiagram
    participant A as Attacker (Red)
    participant V as Victim
    participant D as Detector (Blue)
    A->>V: 1. Recon (enumera endpoints) [T1595]
    V-->>D: logs de acesso
    D-->>D: 🔵 alerta Active Scanning
    A->>V: 2. Brute force /login [T1110]
    V-->>D: auth_attempt (falhas)
    D-->>D: 🟠 alerta Brute Force
    A->>V: login com sucesso (admin/password123)
    V-->>D: auth_attempt (sucesso)
    D-->>D: 🔴 alerta Brute Force BEM-SUCEDIDO
    A->>V: 3. Path traversal /files [T1083]
    V-->>D: file_access (traversal)
    D-->>D: 🟠 alerta Directory Discovery
    A->>V: 4. Exfil simulada — múltiplos GETs data.csv [T1041]
    V-->>D: file_access (repetido)
    D-->>D: 🟠 alerta Exfiltration Over C2
```
