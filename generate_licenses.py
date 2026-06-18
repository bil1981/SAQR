#!/usr/bin/env python3
"""
Générateur de clés de licence pour SIEM Dashboard.
Script administrateur pour générer des clés de licence.
"""

import sys
import json
from pathlib import Path
from license_manager import LicenseManager, generate_demo_licenses


def print_header():
    """Afficher le header."""
    print("\n" + "="*70)
    print("SIEM Dashboard - Générateur de Clés de Licence")
    print("="*70 + "\n")


def print_menu():
    """Afficher le menu principal."""
    print("\nOptions disponibles:")
    print("1. Générer une nouvelle clé de licence")
    print("2. Afficher les clés de démo")
    print("3. Sauvegarder une clé de licence")
    print("4. Charger et afficher une licence")
    print("5. Quitter")
    print()


def generate_single_license():
    """Générer une seule clé de licence."""
    print("\n--- Génération d'une Clé de Licence ---\n")
    
    client_name = input("Nom du client: ").strip()
    if not client_name:
        client_name = "Client Standard"
    
    print("\nValidité:")
    print("  0 = Illimitée")
    print("  Autre = Nombre de jours")
    
    try:
        days = int(input("\nNombre de jours de validité (0=illimitée): ").strip() or "365")
    except ValueError:
        days = 365
    
    manager = LicenseManager()
    license_data = manager.generate_license_key(days, client_name)
    
    print("\n" + "-"*70)
    print("✓ CLÉS GÉNÉRÉES:")
    print("-"*70)
    print(f"\nClient: {license_data['client_name']}")
    print(f"Clé de Licence: {license_data['license_key']}")
    print(f"Date d'émission: {license_data['issued_date'][:10]}")
    if license_data['expiration_date']:
        print(f"Date d'expiration: {license_data['expiration_date'][:10]}")
    else:
        print("Date d'expiration: Illimitée")
    print(f"Version: {license_data['version']}")
    print("-"*70)
    
    return license_data


def show_demo_licenses():
    """Afficher les clés de démo."""
    print("\n--- Clés de Démonstration ---\n")
    
    demo_licenses = generate_demo_licenses()
    
    for i, license_data in enumerate(demo_licenses, 1):
        print(f"\n{i}. {license_data['client_name']}")
        print(f"   Clé: {license_data['license_key']}")
        print(f"   Validité: {license_data['days_valid']} jours" if license_data['days_valid'] > 0 else "   Validité: Illimitée")
        print(f"   Date d'émission: {license_data['issued_date'][:10]}")


def save_license(license_data):
    """Sauvegarder une licence."""
    print("\n--- Sauvegarde de la Licence ---\n")
    
    manager = LicenseManager()
    
    # Demander le chemin (optionnel)
    save_path = input("Chemin de sauvegarde (appuyez sur Entrée pour le dossier courant): ").strip()
    
    if save_path:
        manager.license_path = Path(save_path) / manager.LICENSE_FILE
    
    # Créer le répertoire s'il n'existe pas
    manager.license_path.parent.mkdir(parents=True, exist_ok=True)
    
    if manager.save_license(license_data):
        print(f"\n✓ Licence sauvegardée avec succès!")
        print(f"   Localisation: {manager.license_path.absolute()}")
        
        # Afficher le contenu du fichier
        print("\n   Contenu du fichier:")
        print("   " + "-"*50)
        with open(manager.license_path, 'r') as f:
            for line in f:
                print(f"   {line.rstrip()}")
        print("   " + "-"*50)
    else:
        print(f"\n✗ Erreur lors de la sauvegarde de la licence")


def load_and_display_license():
    """Charger et afficher une licence."""
    print("\n--- Vérification d'une Licence ---\n")
    
    file_path = input("Chemin du fichier de licence: ").strip()
    
    if not file_path:
        print("Erreur: Veuillez fournir un chemin")
        return
    
    try:
        with open(file_path, 'r') as f:
            license_data = json.load(f)
        
        manager = LicenseManager()
        is_valid, message = manager.is_license_valid(license_data)
        
        print("\n" + "-"*70)
        print("INFORMATIONS DE LICENCE:")
        print("-"*70)
        print(f"\nClient: {license_data.get('client_name', 'Inconnu')}")
        print(f"Clé: {license_data.get('license_key', 'N/A')}")
        print(f"Date d'émission: {license_data.get('issued_date', 'N/A')[:10]}")
        print(f"Date d'expiration: {license_data.get('expiration_date', 'Illimitée')[:10] if license_data.get('expiration_date') else 'Illimitée'}")
        print(f"\nStatut: {'✓ VALIDE' if is_valid else '✗ INVALIDE'}")
        print(f"Message: {message}")
        print("-"*70)
    
    except FileNotFoundError:
        print(f"✗ Fichier non trouvé: {file_path}")
    except json.JSONDecodeError:
        print("✗ Fichier invalide (JSON mal formé)")
    except Exception as e:
        print(f"✗ Erreur: {e}")


def main():
    """Fonction principale."""
    print_header()
    
    last_license = None
    
    while True:
        print_menu()
        choice = input("Choisissez une option (1-5): ").strip()
        
        if choice == "1":
            last_license = generate_single_license()
        
        elif choice == "2":
            show_demo_licenses()
        
        elif choice == "3":
            if last_license is None:
                print("\n✗ Aucune clé générée. Veuillez d'abord générer une clé (option 1)")
            else:
                save_license(last_license)
        
        elif choice == "4":
            load_and_display_license()
        
        elif choice == "5":
            print("\nAu revoir!\n")
            sys.exit(0)
        
        else:
            print("\n✗ Option invalide. Veuillez choisir 1-5")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nInterruption par l'utilisateur.")
        sys.exit(0)
