#!/bin/bash

set -e

BUILD_TYPE="full"
CLEAN=false
TEST=false
OPEN_DIST=false

# Parse arguments
for arg in "$@"; do
  case $arg in
    --clean) CLEAN=true ;;
    --test) TEST=true ;;
    --open) OPEN_DIST=true ;;
    --type=*) BUILD_TYPE="${arg#*=}" ;;
  esac
done

PROJECT_DIR=$(pwd)
DIST_DIR="$PROJECT_DIR/dist"
BUILD_DIR="$PROJECT_DIR/build"

echo "[INFO] Projet: $PROJECT_DIR"
echo "[INFO] Type de build: $BUILD_TYPE"

# 1. Clean
if [ "$CLEAN" = true ]; then
    echo "[INFO] Nettoyage..."
    rm -rf "$DIST_DIR" "$BUILD_DIR" *.spec || true
    echo "[OK] Nettoyage terminé"
fi

# 2. Génération fichiers
echo "[INFO] Génération build..."
python3 build_installer.py
echo "[OK] Fichiers générés"

# 3. Installer PyInstaller
echo "[INFO] Installation PyInstaller..."
pip install --upgrade pyinstaller > /dev/null
echo "[OK] PyInstaller prêt"

# 4. Build
echo "[INFO] Build PyInstaller..."

if [ "$BUILD_TYPE" = "quick" ]; then
    MODE="--onedir"
else
    MODE="--onefile"
fi

pyinstaller \
  --name SIEM-Dashboard \
  $MODE \
  --add-data "templates:templates" \
  --add-data "static:static" \
  --paths . \
  --collect-all tkinter \
  --hidden-import tkinter \
  --collect-all flask \
  --collect-all psycopg2 \
  --hidden-import psycopg2 \
  --hidden-import flask \
  --hidden-import main \
  --hidden-import config \
  --hidden-import routes \
  --hidden-import search \
  --hidden-import dotenv \
  --hidden-import license_manager \
  app_launcher-Copie.py

echo "[OK] Build terminé"

# 5. Packaging Linux propre
echo "[INFO] Création package client..."

PACKAGE_DIR="$DIST_DIR/SIEM-Dashboard-linux"

mkdir -p "$PACKAGE_DIR"

if [ -f "$DIST_DIR/SIEM-Dashboard" ]; then
    cp "$DIST_DIR/SIEM-Dashboard" "$PACKAGE_DIR/"
    chmod +x "$PACKAGE_DIR/SIEM-Dashboard"
elif [ -d "$DIST_DIR/SIEM-Dashboard" ]; then
    cp -r "$DIST_DIR/SIEM-Dashboard" "$PACKAGE_DIR/"
fi

# Ajout fichiers utiles
cp -r templates "$PACKAGE_DIR/" 2>/dev/null || true
cp -r static "$PACKAGE_DIR/" 2>/dev/null || true

echo "[OK] Package prêt: $PACKAGE_DIR"

# 6. Test
if [ "$TEST" = true ]; then
    echo "[INFO] Test lancement..."
    "$PACKAGE_DIR/SIEM-Dashboard" &
    sleep 5
    echo "[OK] Test OK"
fi

# 7. Ouvrir dossier
if [ "$OPEN_DIST" = true ]; then
    xdg-open "$DIST_DIR"
fi

echo "=== BUILD TERMINÉ ==="
echo "Lancer avec: ./SIEM-Dashboard"


