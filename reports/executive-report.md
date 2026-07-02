# 🛡️ Relatório Executivo — Exercício Purple Team
_Gerado em 2026-07-02 07:37 UTC · Ambiente de laboratório controlado_

## Sumário para a Gestão

Durante o exercício foram detetadas **4 atividades suspeitas** originadas de um atacante simulado. Veredito: **COMPROMETIDO — acesso obtido**.

| Indicador | Valor |
|-----------|-------|
| Alertas totais | 4 |
| Alertas críticos | 1 |
| Alertas altos | 2 |
| Índice de risco | 25 |
| Técnicas MITRE observadas | 4 |

## Impacto no Negócio

Um atacante conseguiu **autenticar-se com sucesso** após um ataque de força bruta, indicando credenciais fracas e ausência de bloqueio de conta. Numa aplicação real, isto significaria acesso não autorizado a dados.

## Recomendações Prioritárias

1. **Impor MFA** e bloqueio de conta após tentativas falhadas (mitiga T1110).
2. **Política de palavras-passe fortes** e rotação de credenciais.
3. **WAF + rate limiting** para travar enumeração e path traversal (T1595, T1083).
4. **Manter e afinar a deteção** — os alertas dispararam; formalizar o playbook de resposta.

> Detalhe técnico completo no relatório técnico anexo (`technical-report.md`).