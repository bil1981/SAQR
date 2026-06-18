#!/usr/bin/env python3
"""
Script de test du système de gestion de licence SIEM Dashboard.
Test la génération, validation et stockage des clés de licence.
"""

import sys
from pathlib import Path
from license_manager import LicenseManager, generate_demo_licenses


def print_header():
    """Afficher le header."""
    print("\n" + "="*70)
    print("TEST - Gestion de Licence SIEM Dashboard")
    print("="*70 + "\n")


def test_license_generation():
    """Tester la génération de clés."""
    print("1️⃣  TEST: Génération de Clés")
    print("-" * 70)
    
    manager = LicenseManager()
    
    # Générer une clé de test
    license_data = manager.generate_license_key(30, "Test Client")
    
    assert license_data, "❌ Génération échouée"
    assert "license_key" in license_data, "❌ Clé manquante"
    assert license_data["days_valid"] == 30, "❌ Validité incorrecte"
    
    print(f"✅ Clé générée: {license_data['license_key']}")
    print(f"✅ Client: {license_data['client_name']}")
    print(f"✅ Validité: {license_data['days_valid']} jours\n")
    
    return license_data


def test_license_save_load(license_data):
    """Tester la sauvegarde et chargement."""
    print("2️⃣  TEST: Sauvegarde et Chargement")
    print("-" * 70)
    
    manager = LicenseManager()
    
    # Sauvegarder
    success = manager.save_license(license_data)
    assert success, "❌ Sauvegarde échouée"
    print(f"✅ Licence sauvegardée")
    
    # Charger
    loaded = manager.load_license()
    assert loaded is not None, "❌ Chargement échoué"
    assert loaded["license_key"] == license_data["license_key"], "❌ Clé ne correspond pas"
    print(f"✅ Licence chargée correctement\n")
    
    return loaded


def test_license_validation(license_data):
    """Tester la validation."""
    print("3️⃣  TEST: Validation")
    print("-" * 70)
    
    manager = LicenseManager()
    
    # Valider
    is_valid, message = manager.is_license_valid(license_data)
    assert is_valid, f"❌ Validation échouée: {message}"
    print(f"✅ Licence valide: {message}\n")


def test_key_format_validation():
    """Tester la validation du format."""
    print("4️⃣  TEST: Validation de Format")
    print("-" * 70)
    
    manager = LicenseManager()
    
    # Test formats valides
    valid_keys = [
        "A1B2-C3D4-E5F6-ABCD",
        "0000-1111-2222-3333",
        "FFFF-AAAA-BBBB-CCCC"
    ]
    
    for key in valid_keys:
        is_valid, msg = manager.validate_license_key(key)
        assert is_valid, f"❌ '{key}' devrait être valide: {msg}"
        print(f"✅ Format valide: {key}")
    
    # Test formats invalides
    invalid_keys = [
        "INVALID",
        "A1B2-C3D4-E5F6",
        "A1B2-C3D4-E5F6-ABCD-EXTRA",
        "ABCG-ABCG-ABCG-ABCG"  # Contient G qui n'est pas en hexa
    ]
    
    print()
    for key in invalid_keys:
        is_valid, msg = manager.validate_license_key(key)
        assert not is_valid, f"❌ '{key}' devrait être invalide"
        print(f"✅ Format rejeté: {key}")
    
    print()


def test_demo_licenses():
    """Tester la génération de démo."""
    print("5️⃣  TEST: Clés de Démo")
    print("-" * 70)
    
    licenses = generate_demo_licenses()
    assert len(licenses) == 5, f"❌ 5 démos attendues, {len(licenses)} reçues"
    
    for i, lic in enumerate(licenses, 1):
        print(f"✅ Démo {i}: {lic['license_key']} ({lic['client_name']})")
    
    print()


def test_license_info():
    """Tester les infos de licence."""
    print("6️⃣  TEST: Informations de Licence")
    print("-" * 70)
    
    manager = LicenseManager()
    
    # Créer et sauvegarder
    license_data = manager.generate_license_key(90, "Test Info")
    manager.save_license(license_data)
    
    # Récupérer les infos
    info = manager.get_license_info()
    assert info is not None, "❌ Info est None"
    assert info["client_name"] == "Test Info", "❌ Nom client incorrect"
    assert info["is_valid"], "❌ Licence invalide"
    
    print(f"✅ Client: {info['client_name']}")
    print(f"✅ Clé: {info['license_key']}")
    print(f"✅ Statut: {info['status']}")
    print(f"✅ Valide: {info['is_valid']}\n")


def test_no_license():
    """Tester quand pas de licence."""
    print("7️⃣  TEST: Pas de Licence")
    print("-" * 70)
    
    # Créer un manager avec un dossier temporaire
    temp_dir = Path("./test_temp")
    temp_dir.mkdir(exist_ok=True)
    
    manager = LicenseManager(temp_dir)
    
    # Supprimer la licence si elle existe
    if manager.license_path.exists():
        manager.license_path.unlink()
    
    # Vérifier
    has_license = manager.has_valid_license()
    assert not has_license, "❌ Devrait retourner False"
    print("✅ Pas de licence détectée correctement\n")


def cleanup():
    """Nettoyer les fichiers de test."""
    print("🧹 Nettoyage...")
    import shutil
    
    temp_dir = Path("./test_temp")
    if temp_dir.exists():
        shutil.rmtree(temp_dir)
    
    # Supprimer la licence de test
    license_path = Path("./.license")
    if license_path.exists():
        license_path.unlink()
    
    print("✅ Nettoyage terminé\n")


def main():
    """Fonction principale."""
    print_header()
    
    try:
        # Tests
        license_data = test_license_generation()
        test_license_save_load(license_data)
        test_license_validation(license_data)
        test_key_format_validation()
        test_demo_licenses()
        test_license_info()
        test_no_license()
        
        # Résumé
        print("="*70)
        print("✅ TOUS LES TESTS PASSÉS AVEC SUCCÈS!")
        print("="*70 + "\n")
        
        print("Résumé:")
        print("  ✅ Génération de clés fonctionnelle")
        print("  ✅ Sauvegarde et chargement OK")
        print("  ✅ Validation fonctionnelle")
        print("  ✅ Validation de format OK")
        print("  ✅ Génération de démo OK")
        print("  ✅ Infos de licence OK")
        print("  ✅ Gestion du cas sans licence OK")
        print("\nLe système de licence est prêt pour la production! 🚀\n")
    
    except AssertionError as e:
        print(f"\n❌ TEST ÉCHOUÉ: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ ERREUR: {e}")
        sys.exit(1)
    finally:
        cleanup()


if __name__ == "__main__":
    main()
