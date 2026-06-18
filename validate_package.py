#!/usr/bin/env python3
"""
Script de validation - Vérifie que tous les fichiers sont correctement générés
et que les dépendances sont présentes pour créer le package.
"""

import os
import sys
from pathlib import Path
import subprocess

class PackageValidator:
    def __init__(self):
        self.project_dir = Path(__file__).parent
        self.errors = []
        self.warnings = []
        self.successes = []
    
    def print_header(self, text):
        print(f"\n{'='*70}")
        print(f"  {text}")
        print(f"{'='*70}\n")
    
    def print_success(self, msg):
        print(f"✓ {msg}")
        self.successes.append(msg)
    
    def print_warning(self, msg):
        print(f"⚠ {msg}")
        self.warnings.append(msg)
    
    def print_error(self, msg):
        print(f"✗ {msg}")
        self.errors.append(msg)
    
    def check_python_version(self):
        """Vérifier la version de Python."""
        self.print_header("1. Vérification de Python")
        version = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
        print(f"Version Python: {version}")
        
        if sys.version_info >= (3, 8):
            self.print_success(f"Python {version} OK (>= 3.8 requis)")
            return True
        else:
            self.print_error(f"Python {version} trop ancien (3.8+ requis)")
            return False
    
    def check_generated_files(self):
        """Vérifier que les fichiers générés existent."""
        self.print_header("2. Vérification des Fichiers Générés")
        
        required_files = {
            'build_installer.py': 'Script de génération (doit exister)',
            'app_launcher.py': 'Lanceur d\'application',
            'setup_config.py': 'Assistant de configuration',
            'installer.nsi': 'Script NSIS',
            'BUILD_GUIDE.md': 'Guide technique',
            'PACKAGE_GUIDE.md': 'Guide de package',
            'build_package.ps1': 'Script PowerShell',
        }
        
        all_ok = True
        for filename, description in required_files.items():
            filepath = self.project_dir / filename
            
            # build_installer.py doit exister, les autres seront générés
            if filename == 'build_installer.py':
                if filepath.exists():
                    self.print_success(f"{filename}: {description}")
                else:
                    self.print_error(f"{filename}: {description} - MANQUANT")
                    all_ok = False
            else:
                if filepath.exists():
                    size = filepath.stat().st_size
                    self.print_success(f"{filename}: {description} ({size} bytes)")
                else:
                    self.print_warning(f"{filename}: {description} - À générer")
        
        return all_ok
    
    def check_required_packages(self):
        """Vérifier que les packages Python requis sont installés."""
        self.print_header("3. Vérification des Dépendances Python")
        
        required_packages = {
            'Flask': 'Web framework',
            'psycopg2': 'PostgreSQL driver',
            'python-dotenv': 'Configuration (.env)',
        }
        
        all_ok = True
        for package, description in required_packages.items():
            try:
                __import__(package.replace('-', '_'))
                self.print_success(f"{package}: {description}")
            except ImportError:
                self.print_warning(f"{package}: {description} - À installer")
                all_ok = False
        
        # Vérifier PyInstaller (nécessaire pour le build)
        try:
            __import__('PyInstaller')
            self.print_success("PyInstaller: Outil de packaging")
        except ImportError:
            self.print_warning("PyInstaller: Outil de packaging - À installer")
        
        return all_ok
    
    def check_source_files(self):
        """Vérifier que les fichiers source essentiels existent."""
        self.print_header("4. Vérification des Fichiers Source")
        
        required_sources = [
            'main.py',
            'config.py',
            'requirements.txt',
            'templates/search.html',
            'search/search_routes.py',
            'search/search_data.py',
        ]
        
        all_ok = True
        for filepath in required_sources:
            full_path = self.project_dir / filepath
            if full_path.exists():
                self.print_success(f"{filepath}")
            else:
                self.print_error(f"{filepath} - MANQUANT")
                all_ok = False
        
        return all_ok
    
    def check_nsis(self):
        """Vérifier que NSIS est installé (optionnel)."""
        self.print_header("5. Vérification de NSIS (Optionnel)")
        
        nsis_paths = [
            r"C:\Program Files (x86)\NSIS\makensis.exe",
            r"C:\Program Files\NSIS\makensis.exe",
        ]
        
        for nsis_path in nsis_paths:
            if os.path.exists(nsis_path):
                self.print_success(f"NSIS trouvé: {nsis_path}")
                return True
        
        self.print_warning("NSIS non trouvé - L'installateur NSIS ne pourra pas être créé")
        self.print_warning("Télécharger: https://nsis.sourceforge.io/Download")
        return False
    
    def check_disk_space(self):
        """Vérifier qu'il y a assez d'espace disque."""
        self.print_header("6. Vérification d'Espace Disque")
        
        import shutil
        total, used, free = shutil.disk_usage(self.project_dir)
        
        free_gb = free / (1024**3)
        print(f"Espace libre: {free_gb:.2f} GB")
        
        # Environ 1 GB requis
        if free_gb > 1:
            self.print_success(f"Espace disque OK ({free_gb:.2f} GB)")
            return True
        else:
            self.print_error(f"Espace disque insuffisant ({free_gb:.2f} GB < 1 GB)")
            return False
    
    def generate_missing_files(self):
        """Générer les fichiers manquants."""
        self.print_header("7. Génération des Fichiers Manquants")
        
        build_installer = self.project_dir / 'build_installer.py'
        if build_installer.exists():
            print("Exécution de build_installer.py...")
            try:
                result = subprocess.run(
                    [sys.executable, str(build_installer)],
                    cwd=self.project_dir,
                    capture_output=True,
                    text=True,
                    timeout=30
                )
                
                if result.returncode == 0:
                    self.print_success("Fichiers générés avec succès")
                    return True
                else:
                    self.print_error(f"Erreur lors de la génération: {result.stderr}")
                    return False
            except subprocess.TimeoutExpired:
                self.print_error("Timeout lors de la génération")
                return False
            except Exception as e:
                self.print_error(f"Erreur: {e}")
                return False
        else:
            self.print_warning("build_installer.py non trouvé, génération ignorée")
            return False
    
    def generate_report(self):
        """Générer un rapport final."""
        self.print_header("Rapport de Validation")
        
        print(f"Succès: {len(self.successes)}")
        print(f"Avertissements: {len(self.warnings)}")
        print(f"Erreurs: {len(self.errors)}")
        
        if self.errors:
            print("\n🔴 ERREURS (doivent être corrigées):")
            for error in self.errors:
                print(f"  - {error}")
        
        if self.warnings:
            print("\n🟡 AVERTISSEMENTS (peuvent être ignorés):")
            for warning in self.warnings:
                print(f"  - {warning}")
        
        print("\n✅ PROCHAINES ÉTAPES:")
        if not self.errors:
            print("1. Installer les dépendances manquantes (pip install -r requirements.txt)")
            print("2. Lancer: python build_installer.py (si pas déjà fait)")
            print("3. Exécuter: .\\build_package.ps1 -BuildType full")
            print("4. L'installateur sera créé dans dist/")
        else:
            print("Corriger d'abord les erreurs ci-dessus")
        
        return len(self.errors) == 0
    
    def run_all_checks(self):
        """Exécuter tous les contrôles."""
        print("\n")
        print("╔" + "="*68 + "╗")
        print("║" + " "*68 + "║")
        print("║" + "  VALIDATEUR DE PACKAGE - SIEM DASHBOARD".center(68) + "║")
        print("║" + " "*68 + "║")
        print("╚" + "="*68 + "╝")
        
        checks = [
            ('Python Version', self.check_python_version),
            ('Fichiers Générés', self.check_generated_files),
            ('Dépendances Python', self.check_required_packages),
            ('Fichiers Source', self.check_source_files),
            ('NSIS', self.check_nsis),
            ('Espace Disque', self.check_disk_space),
            ('Génération', self.generate_missing_files),
        ]
        
        results = []
        for name, check_func in checks:
            try:
                results.append(check_func())
            except Exception as e:
                print(f"Erreur lors du contrôle: {e}")
                results.append(False)
        
        success = self.generate_report()
        
        if success and all(results):
            print("\n🎉 Tous les contrôles sont passés!")
            return 0
        else:
            print("\n⚠️ Certains contrôles ont échoué. Voir ci-dessus pour les détails.")
            return 1


if __name__ == "__main__":
    validator = PackageValidator()
    exit_code = validator.run_all_checks()
    sys.exit(exit_code)
