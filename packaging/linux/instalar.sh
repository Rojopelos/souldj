#!/bin/sh
# Crea el acceso directo de SoulDJ en el menú de aplicaciones (Linux). / Adds SoulDJ to the applications menu.
DIR="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$HOME/.local/share/applications"
sed "s|@DIR@|$DIR|g" "$DIR/souldj.desktop" > "$HOME/.local/share/applications/souldj.desktop"
chmod +x "$HOME/.local/share/applications/souldj.desktop" "$DIR/SoulDJ"
command -v update-desktop-database >/dev/null && update-desktop-database "$HOME/.local/share/applications" >/dev/null 2>&1
echo "SoulDJ añadido al menú de aplicaciones / SoulDJ added to the applications menu"
