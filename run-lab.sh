#!/usr/bin/env bash
# Orquestra o exercício completo: sobe o range, executa o ataque, gera relatórios.
set -euo pipefail

echo "🧹 Limpar logs anteriores..."
rm -f logs/victim.log logs/alerts.jsonl

echo "🚀 A subir o range (victim + detector)..."
docker compose up -d --build victim detector

echo "⏳ A aguardar que a vítima fique saudável..."
sleep 8

echo "⚔️  A executar a cadeia de ataque..."
docker compose up --build attacker   # corre até terminar

echo "⏳ A dar tempo ao detetor para processar os últimos eventos..."
sleep 3

echo "📊 A gerar relatórios..."
python3 reports/generate_reports.py --alerts logs/alerts.jsonl --outdir reports

echo ""
echo "✅ Concluído! Alertas em logs/alerts.jsonl"
echo "   📄 reports/executive-report.md  (para CISO)"
echo "   📄 reports/technical-report.md  (para a equipa)"
echo ""
echo "🛑 Para parar tudo:  docker compose down"
