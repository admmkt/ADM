#!/data/data/com.termux/files/usr/bin/bash
# Instala o que falta no Termux (Android) e inicia o Terminal de bolso.
set -e
cd "$(dirname "$0")"
if ! command -v python >/dev/null || ! command -v Xvnc >/dev/null || ! python -c 'import tkinter' 2>/dev/null; then
  pkg update -y
  pkg install -y x11-repo
  pkg install -y python tigervnc openbox
  pkg install -y python-tkinter || echo "Não achei o pacote python-tkinter. Procure o nome atual com: pkg search tkinter"
fi
command -v termux-wake-lock >/dev/null && termux-wake-lock || true
exec python servidor.py "$@"
