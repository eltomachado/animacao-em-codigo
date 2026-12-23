#!/usr/bin/env bash
# Animacao em codigo: instalador para Mac e Linux.
# Tudo fica em ~/animacao-em-codigo. Para desinstalar, apague essa pasta e
# ~/.claude/skills/animacao-em-codigo.
set -euo pipefail
AQUI="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BASE="$HOME/animacao-em-codigo"
SKILL="${CLAUDE_CONFIG_DIR:-$HOME/.claude}/skills/animacao-em-codigo"
MOTOR=6f317821e63c1afcaac873d3973aebe5cab3b87d
VOZ=https://huggingface.co/rhasspy/piper-voices/resolve/97f2183611472245675bc257b5849a85ad0e853e/pt/pt_BR/faber/medium
passo() { printf '\n[%s de 6] %s\n' "$1" "$2"; }
falha() { printf '\nPAROU: %s\n' "$1"; echo "Copie esta tela inteira e cole no Claude Code. Ele te ajuda a resolver."; exit 1; }
trap 'falha "erro na linha $LINENO do instalador"' ERR
baixa() { curl -fL --retry 3 --progress-bar "$1" -o "$2" || falha "nao consegui baixar $1 (confira a internet)"; }
soma() { if command -v shasum >/dev/null; then shasum -a 256 "$1"; else sha256sum "$1"; fi | cut -d' ' -f1; }

[ -f "$AQUI/skill/SKILL.md" ] || falha "descompacte o zip inteiro antes de instalar"
mkdir -p "$BASE/bin" "$BASE/voz" "$BASE/historias"
export UV_UNMANAGED_INSTALL="$BASE/bin" UV_CACHE_DIR="$BASE/.cache" \
       UV_PYTHON_INSTALL_DIR="$BASE/bin/python" UV_PYTHON_PREFERENCE=only-managed

passo 1 "Baixando o instalador de Python"
[ -x "$BASE/bin/uv" ] || { curl -fLsS https://astral.sh/uv/0.14.0/install.sh -o "$BASE/bin/uv.sh"; sh "$BASE/bin/uv.sh" >/dev/null 2>&1; }

passo 2 "Baixando o motor que desenha"
if [ "$(cat "$BASE/motor/.versao" 2>/dev/null)" != "$MOTOR" ]; then
  [ -d "$BASE/motor" ] && mv "$BASE/motor" "$BASE/motor-antigo-$(date +%Y%m%d-%H%M%S)"
  baixa "https://github.com/nocodehack/animation-engine/archive/$MOTOR.tar.gz" "$BASE/motor.tar.gz"
  tar -xzf "$BASE/motor.tar.gz" -C "$BASE"
  mv "$BASE/animation-engine-$MOTOR" "$BASE/motor"
  rm -f "$BASE/motor.tar.gz"
  echo "$MOTOR" > "$BASE/motor/.versao"
fi

passo 3 "Instalando as bibliotecas (e a parte mais demorada)"
PY="$BASE/motor/.venv/bin/python"
[ -x "$PY" ] || "$BASE/bin/uv" venv -q --python 3.12 "$BASE/motor/.venv"
"$BASE/bin/uv" pip install --python "$PY" --only-binary :all: -r "$AQUI/ferramentas/bibliotecas.txt"

passo 4 "Baixando a voz em portugues (63 MB)"
if [ ! -f "$BASE/voz/pt_BR-faber-medium.onnx" ]; then
  baixa "$VOZ/pt_BR-faber-medium.onnx" "$BASE/voz/baixando"
  [ "$(soma "$BASE/voz/baixando")" = 75e913eb463db0b6ac7ddf68d3e4c9ac19ace36dc3b710a81039b448352b8ffc ] || falha "a voz baixou incompleta, rode de novo"
  mv "$BASE/voz/baixando" "$BASE/voz/pt_BR-faber-medium.onnx"
fi
baixa "$VOZ/pt_BR-faber-medium.onnx.json" "$BASE/voz/pt_BR-faber-medium.onnx.json"

passo 5 "Ligando no Claude Code"
mkdir -p "$SKILL" "$BASE/ferramentas" "$BASE/modelo" "$BASE/modelo-casa"
cp "$AQUI/skill/SKILL.md" "$SKILL/SKILL.md"
cp "$AQUI"/ferramentas/* "$BASE/ferramentas/"
cp "$AQUI"/modelo/* "$BASE/modelo/"
cp "$AQUI"/modelo-casa/* "$BASE/modelo-casa/"
cp "$AQUI/LICENCAS.txt" "$BASE/"

passo 6 "Testando"
"$PY" "$BASE/ferramentas/gerar-voz.py" "$BASE/.teste" "Oi. Tudo certo por aqui." >/dev/null
echo "OK    voz"
rm -rf "$BASE/.teste" "$BASE/.cache"
cd "$BASE/motor"
"$PY" -m engine doctor || falha "o teste da maquina nao passou, veja a linha FAIL acima"
"$PY" -m engine still "$BASE/modelo" --at 2 >/dev/null
echo "OK    desenho: $BASE/modelo/out/grid.jpg"
printf '\nPRONTO.\nSe foi o Claude que instalou: continue na mesma conversa.\nSe voce instalou na mao: feche e abra o Claude Code e conte a sua historia.\n\n'
