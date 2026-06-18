"""
Gestionnaire de licence pour SIEM Dashboard.
Gestion simple de clés de licence locales.
"""

from email.mime import message
import os
import json
import hashlib
import uuid
import sys
from pathlib import Path
from datetime import datetime, timedelta


class LicenseManager:
    """Gestionnaire de licence pour SIEM Dashboard."""
    
    LICENSE_FILE = ".license"
    LICENSE_KEY_LENGTH = 32  # Longueur de la clé générée
    
    def __init__(self, app_dir=None):
        """
        Initialiser le gestionnaire de licence.
        
        Args:
            app_dir: Répertoire de l'application (par défaut: répertoire du script)
        """
        if getattr(sys, 'frozen', False):
            # Cas .exe
            app_dir = Path(sys.executable).parent
        else:
            # Cas script python
            app_dir = Path(__file__).parent
        
        self.app_dir = app_dir
        self.license_path = app_dir / self.LICENSE_FILE
    
    def generate_license_key(self, days_valid=365, client_name="Standard"):
        """
        Générer une clé de licence.
        
        Args:
            days_valid: Nombre de jours de validité (0 = illimité)
            client_name: Nom du client
            
        Returns:
            dict: Dictionnaire contenant la clé et les détails
        """
        # Générer un UUID unique
        unique_id = str(uuid.uuid4()).replace('-', '')[:16].upper()
        
        # Ajouter un hash basé sur la date
        date_hash = hashlib.md5(str(datetime.now()).encode()).hexdigest()[:8].upper()
        
        # Construire la clé au format: XXXX-XXXX-XXXX-XXXX
        license_key = f"{unique_id[:4]}-{unique_id[4:8]}-{date_hash[:4]}-{date_hash[4:8]}"
        
        # Créer la date d'expiration
        expiration_date = None
        if days_valid > 0:
            expiration_date = (datetime.now() + timedelta(days=days_valid)).isoformat()
        
        # Créer le dictionnaire de licence
        license_data = {
            "license_key": license_key,
            "client_name": client_name,
            "issued_date": datetime.now().isoformat(),
            "expiration_date": expiration_date,
            "days_valid": days_valid,
            "version": "1.0"
        }
        
        return license_data
    
    def save_license(self, license_data):
        """
        Sauvegarder la licence dans un fichier.
        
        Args:
            license_data: Dictionnaire contenant les données de licence
            
        Returns:
            bool: True si succès, False sinon
        """
        try:
            with open(self.license_path, 'w') as f:
                json.dump(license_data, f, indent=2)
            return True
        except Exception as e:
            print(f"Erreur lors de la sauvegarde de la licence: {e}")
            return False
    
    def load_license(self):
        """
        Charger la licence depuis le fichier.
        
        Returns:
            dict: Dictionnaire contenant les données de licence, ou None
        """
        try:
            
            if not self.license_path.exists():
                print("❌ Fichier .license introuvable")
                return None
            
            with open(self.license_path, 'r') as f:
                license_data = json.load(f)
            return license_data
        except Exception as e:
            print(f"Erreur lors de la lecture de la licence: {e}")
            return None
    
    def is_license_valid(self, license_data=None):
        """
        Vérifier si la licence est valide.
        
        Args:
            license_data: Dictionnaire contenant les données de licence
            
        Returns:
            tuple: (is_valid, message)
        """
        if license_data is None:
            license_data = self.load_license()
        
        if license_data is None:
            return False, "Aucune licence trouvée"
        
        # Vérifier la structure de la licence
        required_fields = ["license_key", "client_name", "issued_date"]
        if not all(field in license_data for field in required_fields):
            return False, "Licence invalide: données manquantes"
        
        # Vérifier l'expiration
        if license_data.get("expiration_date"):
            try:
                expiration_date = datetime.fromisoformat(license_data["expiration_date"])
                if datetime.now() > expiration_date:
                    days_left = (expiration_date - datetime.now()).days
                    return False, f"Licence expirée il y a {abs(days_left)} jours"
            except ValueError:
                return False, "Format de date invalide"
        
        # Vérifier le format de la clé
        if not self._validate_key_format(license_data["license_key"]):
            return False, "Format de clé invalide"
        
        return True, "Licence valide"
    
    def _validate_key_format(self, key):
        """
        Valider le format de la clé de licence.
        
        Args:
            key: Clé à valider (format: XXXX-XXXX-XXXX-XXXX)
            
        Returns:
            bool: True si valide, False sinon
        """
        if not isinstance(key, str):
            return False
        
        parts = key.split('-')
        if len(parts) != 4:
            return False
        
        for part in parts:
            if len(part) != 4:
                return False
            if not all(c in '0123456789ABCDEF' for c in part):
                return False
        
        return True
    
    def validate_license_key(self, license_key):
    #    Vérifie que la clé correspond EXACTEMENT à celle du fichier .license
        license_key = license_key.strip().upper()

            # Charger la licence depuis le fichier    
        license_data = self.load_license()
        
        if license_data is None:
            return False, "Aucune licence enregistrée dans .license"

        stored_key = license_data.get("license_key")

        if license_key != stored_key:
            return False, "Clé différente de celle enregistrée"

        # Vérifier validité complète (expiration etc.)
        is_valid, message = self.is_license_valid(license_data)

        return is_valid, message

    
    def has_valid_license(self):
        """
        Vérifier si une licence valide existe.
        
        Returns:
            bool: True si une licence valide existe
        """
        license_data = self.load_license()

        if license_data is None:
            print("❌ Aucun fichier .license")
            return False

        is_valid, message = self.is_license_valid(license_data)

        print(f"🔐 Vérification licence: {message}")

        return is_valid
    
    def get_license_info(self):
        """
        Obtenir les informations sur la licence actuelle.
        
        Returns:
            dict: Informations sur la licence ou None
        """
        license_data = self.load_license()
        if license_data is None:
            return None
        
        is_valid, message = self.is_license_valid(license_data)
        
        info = {
            "client_name": license_data.get("client_name", "Inconnu"),
            "license_key": license_data.get("license_key", "N/A"),
            "issued_date": license_data.get("issued_date", "N/A"),
            "expiration_date": license_data.get("expiration_date", "Illimitée"),
            "is_valid": is_valid,
            "status": message
        }
        
        return info
    
    def remove_license(self):
        """
        Supprimer la licence stockée.
        
        Returns:
            bool: True si succès
        """
        try:
            if self.license_path.exists():
                self.license_path.unlink()
            return True
        except Exception as e:
            print(f"Erreur lors de la suppression de la licence: {e}")
            return False


def generate_demo_licenses():
    """
    Générer quelques clés de démonstration pour les tests.
    
    Returns:
        list: Liste des clés générées
    """
    manager = LicenseManager()
    licenses = []
    
    # Générer 5 clés de démo
    clients = [
        ("Client Test - 365 jours", 365),
        ("Client Trial - 30 jours", 30),
        ("Client Entreprise - Illimité", 0),
        ("Client Partenaire - 90 jours", 90),
        ("Client Premium - 1 an", 365),
    ]
    
    for client_name, days in clients:
        license_data = manager.generate_license_key(days, client_name)
        licenses.append(license_data)
    
    return licenses


if __name__ == "__main__":
    # Script de démonstration
    print("=== Gestionnaire de Licence SIEM Dashboard ===\n")
    
    # Générer des clés de démo
    demo_licenses = generate_demo_licenses()
    
    print("Clés de démonstration générées:\n")
    for i, license_data in enumerate(demo_licenses, 1):
        print(f"{i}. Client: {license_data['client_name']}")
        print(f"   Clé: {license_data['license_key']}")
        print(f"   Validité: {license_data['days_valid']} jours" if license_data['days_valid'] > 0 else "   Validité: Illimitée")
        print()
