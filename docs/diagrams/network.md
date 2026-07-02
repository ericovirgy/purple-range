# Topologia do Purple Range

```mermaid
flowchart LR
    subgraph range[Rede isolada: range]
        ATK[attacker<br/>cadeia de ataque] -->|HTTP| VIC[victim<br/>serviço fraco]
        VIC -->|logs JSON| LOG[(volume /logs)]
        DET[detector<br/>SIEM leve] -->|tail| LOG
        DET -->|alertas| ALERTS[(alerts.jsonl)]
    end
    ALERTS --> REP[generate_reports.py]
    REP --> EXEC[executive-report.md]
    REP --> TECH[technical-report.md]
```
