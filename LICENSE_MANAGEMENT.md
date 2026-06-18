# 🔐 Gestion de Licence - SIEM Dashboard

## Vue d'Ensemble

SIEM Dashboard inclut maintenant un système de gestion de licence local basique pour contrôler l'accès à l'application.

## Fonctionnalités

### ✅ Système de Licence
- **Clés de licence** au format `XXXX-XXXX-XXXX-XXXX`
- **Validation** du format et de l'expiration
- **Stockage local** dans un fichier `.license`
- **Activation simple** via interface graphique

### ✅ Pour les Administrateurs
- Générateur de clés de licence
- Gestion de validité (jours, illimitée)
- Export des clés pour distribution
- Vérification des licences actives

## 🚀 Utilisation

### 1️⃣ Démarrage de l'Application

Lorsque vous lancez `SIEM-Dashboard.exe`:

```
↓
Vérification de la licence
    ↓
Si licence valide → Affiche les infos et demande si on continue
    ↓
Si pas de licence → Affiche l'écran d'activation de licence
```

### 2️⃣ Activation d'une Licence

L'utilisateur doit entrer une clé de licence valide au format:
```
XXXX-XXXX-XXXX-XXXX
```

Exemple:
```
A1B2-C3D4-E5F6-G7H8
```

## 🔑 Génération de Clés de Licence

### Pour les Administrateurs

#### Méthode 1: Script Interactif (Recommandé)

```powershell
cd C:\Python\SIEM\SAKAR
python generate_licenses.py
```

Menu disponible:
1. **Générer une nouvelle clé** - Créer une clé personnalisée
2. **Afficher les clés de démo** - 5 clés d'exemple
3. **Sauvegarder une clé** - Exporter au format JSON
4. **Charger et vérifier** - Valider une clé existante
5. **Quitter**

#### Méthode 2: Script Python (Programmation)

```python
from license_manager import LicenseManager

manager = LicenseManager()

# Générer une clé pour 365 jours
license_data = manager.generate_license_key(365, "Client ABC")

# Sauvegarder
manager.save_license(license_data)

# Résultat
print(license_data['license_key'])  # A1B2-C3D4-E5F6-G7H8
```

## 📋 Structure du Fichier de Licence

Le fichier `.license` stocké localement:

```json
{
  "license_key": "A1B2-C3D4-E5F6-G7H8",
  "client_name": "Client ABC",
  "issued_date": "2026-05-03T10:30:45.123456",
  "expiration_date": "2027-05-03T10:30:45.123456",
  "days_valid": 365,
  "version": "1.0"
}
```

### Champs:
- **license_key**: Clé unique au format XXXX-XXXX-XXXX-XXXX
- **client_name**: Nom du client/organisation
- **issued_date**: Date d'émission (ISO 8601)
- **expiration_date**: Date d'expiration ou null (null = illimitée)
- **days_valid**: Durée de validité en jours (0 = illimitée)
- **version**: Version du format de licence

## 📍 Localisation du Fichier de Licence

Le fichier `.license` est stocké dans le même répertoire que l'exécutable:

- **Installation Windows**: `C:\Program Files\SIEM-Dashboard\.license`
- **Version Portable**: Même dossier que `SIEM-Dashboard.exe`
- **Mode Développement**: Même dossier que `app_launcher.py`

## 🔄 Cycle de Vie

### Étape 1: Génération (Administrateur)

```powershell
python generate_licenses.py
# → Saisir les informations
# → Générer la clé
# → Sauvegarder le fichier .license
```

### Étape 2: Distribution

- Distribuer le fichier `.license` aux clients
- Ou distribuer la clé par email/SMS

### Étape 3: Installation (Client)

Option A - **Avec fichier .license**:
1. Placer le fichier `.license` dans le dossier d'installation
2. Lancer l'application
3. Licence automatiquement reconnue

Option B - **Saisie manuelle**:
1. Lancer l'application
2. Écran d'activation affichée
3. Entrer la clé reçue
4. Clé automatiquement sauvegardée

## 🛠️ Mode Développeur

### Clés de Démo

Générer 5 clés de démo:

```python
from license_manager import generate_demo_licenses

licenses = generate_demo_licenses()
for lic in licenses:
    print(lic['license_key'])
```

Résultat:
```
A1B2-C3D4-E5F6-G7H8
B2C3-D4E5-F6G7-H8I9
C3D4-E5F6-G7H8-I9J0
...
```

### Test d'Activation

```python
from license_manager import LicenseManager

manager = LicenseManager()

# Générer une clé
lic = manager.generate_license_key(30, "Test")

# Sauvegarder
manager.save_license(lic)

# Vérifier
is_valid, msg = manager.is_license_valid(lic)
print(f"Valide: {is_valid}, Message: {msg}")
```

## 🔍 Vérification des Licences

### Vérifier une Licence Existante

```python
from license_manager import LicenseManager

manager = LicenseManager("C:\\Program Files\\SIEM-Dashboard")

# Charger
lic = manager.load_license()

# Vérifier validité
is_valid, msg = manager.is_license_valid(lic)

# Afficher infos
info = manager.get_license_info()
print(info)
```

### Exemple de Sortie

```python
{
    'client_name': 'Client ABC',
    'license_key': 'A1B2-C3D4-E5F6-G7H8',
    'issued_date': '2026-05-03',
    'expiration_date': '2027-05-03',
    'is_valid': True,
    'status': 'Licence valide'
}
```

## ⚠️ Cas Spéciaux

### Licence Expirée

```
Status: Licence expirée il y a 5 jours
Action: Demander au client de renouveler la licence
```

### Pas de Licence

```
Status: Aucune licence trouvée
Action: Afficher l'écran d'activation
```

### Format Invalide

```
Status: Format de clé invalide
Action: Expliquer le format correct (XXXX-XXXX-XXXX-XXXX)
```

## 📊 Options de Validité

### Illimitée (Recommandée pour les Clients Permanents)

```python
manager.generate_license_key(days_valid=0, client_name="Client Entreprise")
```

### Temporaire (30 jours - Trial)

```python
manager.generate_license_key(days_valid=30, client_name="Client Trial")
```

### 1 An (Clients Standards)

```python
manager.generate_license_key(days_valid=365, client_name="Client Standard")
```

## 🔐 Sécurité

### Points Actuels

✅ **Validation du format** de clé
✅ **Vérification d'expiration**
✅ **Stockage local** sécurisé

### Améliorations Futures

- Chiffrement du fichier `.license`
- Validation serveur (optionnel)
- Basée sur l'adresse MAC de l'ordinateur
- Clés avec limite d'installations

## 📞 Support

### Problèmes Courants

**Q: L'utilisateur a perdu sa clé**
- Utiliser `generate_licenses.py` pour générer une nouvelle clé
- Envoyer au client

**Q: Licence expirée**
- Générer une nouvelle clé avec une date ultérieure
- Remplacer le fichier `.license`

**Q: Erreur "Format de clé invalide"**
- Vérifier le format: `XXXX-XXXX-XXXX-XXXX`
- Les lettres doivent être en majuscules

**Q: Remplacer la licence existante**
- Supprimer le fichier `.license`
- Relancer l'application
- Entrer la nouvelle clé

---

**Version**: 1.0
**Date**: 3 mai 2026
**Statut**: ✅ Actif