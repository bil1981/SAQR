#!/bin/bash

# Configuration pour arrêter le script en cas d'erreur
set -e

# Couleurs pour le terminal
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# Fonctions d'affichage
info() { echo -e "${CYAN}[INFO] $1${NC}"; }
success() { echo -e "${GREEN}[OK] $1${NC}"; }
warn() { echo -e "${YELLOW}[WARN] $1${NC}"; }
error() { echo -e "${RED}[ERROR] $1${NC}"; }

# Paramètres par défaut
BUILD_TYPE="full"
CLEAN=false
TEST=false

# Analyse des arguments
while [[ "$#" -gt 0 ]]; do
    case $1 in
        --quick) BUILD_TYPE="quick" ;;
        --clean) CLEAN=true ;;
        --test) TEST=true ;;
        *) echo "Unknown parameter: $1"; exit 1 ;;
    esac
    shift
done

# Répertoires
PROJECT_DIR=$(pwd)
DIST_DIR="$PROJECT_DIR/dist"
BUILD_DIR="$PROJECT_DIR/build"

info "Projet: $PROJECT_DIR"
info "Type de build: $BUILD_TYPE"

# Étape 0: Nettoyage
if [ "$CLEAN" = true ]; then
    info "Nettoyage des anciens builds..."
    rm -rf "$DIST_DIR" "$BUILD_DIR" *.spec
    success "Nettoyage terminé"
fi

# Étape 1: Générer les fichiers de build (Python)
info "Génération des fichiers de construction..."
python3 build_installer.py || { error "Échec de build_installer.py"; exit 1; }

# Étape 2: PyInstaller
info "Installation/Mise à jour de PyInstaller..."
pip install --upgrade pyinstaller > /dev/null

# Étape 3: Construction de l'exécutable
info "Construction de l'exécutable PyInstaller ($BUILD_TYPE)..."

# Note: Sous Linux, le séparateur pour --add-data est ":" (contrairement à ";" sur Windows)
COMMON_ARGS=(
    "--name=SIEM-Dashboard"
    "--windowed"
    "--add-data=templates:templates"
    "--add-data=static:static"
    "--paths=."
    "--collect-all=flask"
    "--collect-all=psycopg2"
    "--hidden-import=psycopg2"
    "--hidden-import=flask"
    "--hidden-import=dotenv"
    "app_launcher-Copie.py"
)

if [ "$BUILD_TYPE" = "quick" ]; then
    pyinstaller "${COMMON_ARGS[@]}" --onedir
else
    pyinstaller "${COMMON_ARGS[@]}" --onefile
fi

success "Binaire Linux créé dans $DIST_DIR"

# Étape 4: Création d'une archive (Équivalent propre à l'installateur sous Linux)
info "Création du package de distribution (.tar.gz)..."
cd "$DIST_DIR"
if [ "$BUILD_TYPE" = "quick" ]; then
    tar -czf "SIEM-Dashboard-Linux-Portable.tar.gz" "SIEM-Dashboard/"
else
    tar -czf "SIEM-Dashboard-Linux.tar.gz" "SIEM-Dashboard"
fi
cd "$PROJECT_DIR"
success "Archive de distribution prête"

# Étape 5: Test optionnel
if [ "$TEST" = true ]; then
    info "Lancement du test (5 secondes)..."
    chmod +x "$DIST_DIR/SIEM-Dashboard"
    "$DIST_DIR/SIEM-Dashboard" &
    APP_PID=$!
    sleep 5
    kill $APP_PID || warn "L'application s'était déjà arrêtée."
    success "Test terminé"
fi

info "\n=== Résultats ==="
ls -lh "$DIST_DIR"
success "\nConstruction terminée avec succès !"


