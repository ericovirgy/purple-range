#!/usr/bin/env bash
# record-demo.sh — Captura o exercício completo para demo/GIF.
#
# Pré-requisitos (um dos dois):
#   1. asciinema  (recomendado) → grava .cast, fácil partilhar
#      instalar: sudo apt install asciinema
#   2. script     (fallback)    → grava .typescript, built-in Linux
#
# Uso:
#   ./record-demo.sh              # usa asciinema se disponível; senão script
#   ./record-demo.sh --asciinema  # força asciinema
#   ./record-demo.sh --script     # força script
#
# Output:
#   demo-YYYYMMDD-HHMMSS.cast       (asciinema)
#   demo-YYYYMMDD-HHMMSS.typescript  (script)
#   demo-YYYYMMDD-HHMMSS.txt        (timing file do script)

set -euo pipefail
cd "$(dirname "$0")"

TS="$(date +%Y%m%d-%H%M%S)"
MODE="auto"

# --- parse args ---
case "${1:-auto}" in
  --asciinema) MODE="asciinema" ;;
  --script)    MODE="script" ;;
  auto)        MODE="auto" ;;
  *)           echo "Uso: $0 [--asciinema|--script]" ; exit 1 ;;
esac

# --- detectar ferramenta ---
if [ "$MODE" = "auto" ]; then
  if command -v asciinema &>/dev/null; then
    MODE="asciinema"
  elif command -v script &>/dev/null; then
    MODE="script"
  else
    echo "❌ Nem asciinema nem script disponíveis. Instala um:"
    echo "   sudo apt install asciinema   # recomendado"
    echo "   sudo apt install util-linux  # já vem instalado na maioria"
    exit 1
  fi
fi

echo "🎬 Modo: $MODE"
echo "📁 Output: demo-${TS}.*"
echo ""
echo "⚙️  A gravar o exercício completo..."
echo ""

# --- executar com gravação ---
case "$MODE" in
  asciinema)
    ASCIINEMA_REC=true asciinema rec \
      --overwrite \
      --title "Purple Range — Purple Team Lab Demo" \
      "demo-${TS}.cast" \
      -c "bash -c '
        echo \"🧹 Limpar logs...\" ; rm -f logs/victim.log logs/alerts.jsonl
        echo \"🚀 docker compose up -d --build victim detector\" ; docker compose up -d --build victim detector
        sleep 8
        echo \"⚔️  docker compose up --build attacker\" ; docker compose up --build attacker
        sleep 3
        echo \"📊 python3 reports/generate_reports.py\" ; python3 reports/generate_reports.py --alerts logs/alerts.jsonl --outdir reports
        echo \"\" ; echo \"✅ Concluído!\"
        echo \"🛑 docker compose down\" ; docker compose down
      '"
    echo ""
    echo "✅ Gravado: demo-${TS}.cast"
    echo "🎞️  Para ver: asciinema play demo-${TS}.cast"
    echo "🌐 Para partilhar: asciinema upload demo-${TS}.cast"
    echo "🖼️  Para GIF: asciicast2gif demo-${TS}.cast demo-${TS}.gif"
    echo "   (instalar: npm i -g asciicast2gif ou docker run --rm -v \$PWD:/data asciinema/asciicast2gif demo-${TS}.cast demo-${TS}.gif)"
    ;;

  script)
    script --quiet --timing="demo-${TS}.txt" "demo-${TS}.typescript" -c "bash -c '
      set -e
      echo \"🧹 Limpar logs...\" ; rm -f logs/victim.log logs/alerts.jsonl
      echo \"🚀 docker compose up -d --build victim detector\" ; docker compose up -d --build victim detector
      sleep 8
      echo \"⚔️  docker compose up --build attacker\" ; docker compose up --build attacker
      sleep 3
      echo \"📊 python3 reports/generate_reports.py\" ; python3 reports/generate_reports.py --alerts logs/alerts.jsonl --outdir reports
      echo \"\" ; echo \"✅ Concluído!\"
      echo \"🛑 docker compose down\" ; docker compose down
    '"
    echo ""
    echo "✅ Gravado: demo-${TS}.typescript (+ demo-${TS}.txt timing)"
    echo "🎞️  Para ver: scriptreplay --timing=demo-${TS}.txt demo-${TS}.typescript"
    echo "🖼️  Para converter para GIF, instala o asciinema: sudo apt install asciinema"
    ;;
esac

echo ""
echo "── Fim da gravação ──"
