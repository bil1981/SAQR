# 👨‍💼 SIEM Dashboard - Guide Administrateur (Gestion de Licence)

## 📋 Vue d'Ensemble

En tant qu'administrateur, vous devez:
1. Générer des clés de licence pour les clients
2. Distribuer les clés ou les fichiers `.license`
3. Gérer les renouvellements de licence
4. Dépanner les problèmes de licence

---

## 🔑 Génération de Clés de Licence

### Méthode 1: Générateur Interactif (Recommandé)

```powershell
# Naviguer au dossier du package
cd C:\Path\To\SIEM-Dashboard\release

# Lancer le générateur
python generate_licenses.py
```

**Menu interactif:**
```
1. Générer une nouvelle clé de licence
2. Afficher les clés de démo
3. Sauvegarder une clé de licence
4. Charger et afficher une licence
5. Quitter
```

### Exemple de Génération Interactive

```
Choisissez une option (1-5): 1

--- Génération d'une Clé de Licence ---

Nom du client: Acme Corporation

Validité:
  0 = Illimitée
  Autre = Nombre de jours

Nombre de jours de validité (0=illimitée): 365

--- Résultat ---
Clé de Licence: A1B2-C3D4-E5F6-7890
```

### Méthode 2: Génération par Script Python

```python
from license_manager import LicenseManager

manager = LicenseManager()

# Générer une clé
license_data = manager.generate_license_key(
    days_valid=365,  # 365 jours
    client_name="Acme Corporation"
)

# Afficher la clé
print(f"Clé: {license_data['license_key']}")

# Sauvegarder dans un fichier
manager.save_license(license_data)
```

### Méthode 3: Clés de Démo

Pour générer 5 clés de démonstration:

```powershell
# Lancer le générateur
python generate_licenses.py

# Choisir option 2
Choisissez une option (1-5): 2

# Affichage des 5 clés de démo
```

---

## 📦 Distribution des Licences

### Option A: Fichier `.license` (Recommandé)

**Avantage:** Plus simple, pas besoin de saisir la clé

**Processus:**
1. Générer une clé avec le générateur
2. Sauvegarder dans un fichier `.license`
3. Envoyer le fichier au client
4. Client place le fichier au même dossier que `SIEM-Dashboard.exe`
5. Licence automatiquement reconnue au démarrage

**Exemple:**
```powershell
# Générer
python generate_licenses.py

# Sauvegarder (option 3)
# Résultat: .license créé

# Envoyer au client
Send-Item -Path ".license" -To "client@example.com"
```

### Option B: Clé de Licence (Saisie Manuelle)

**Avantage:** Plus flexible, client peut changer

**Processus:**
1. Générer une clé avec le générateur
2. Envoyer la clé par email/SMS/chat
3. Client lance l'application
4. Écran d'activation affichée
5. Client saisit la clé
6. Licence sauvegardée automatiquement

**Exemple:**
```
Pour: acme@example.com
Objet: Clé de Licence SIEM Dashboard

Bonjour,

Votre clé de licence SIEM Dashboard est:
A1B2-C3D4-E5F6-7890

Format: XXXX-XXXX-XXXX-XXXX

Merci,
Équipe Support
```

---

## 🔄 Gestion des Validités

### Clés Illimitées (Clients Permanents)

```python
manager.generate_license_key(days_valid=0, client_name="Client ABC")
# Résultat: Pas d'expiration
```

**Cas d'usage:**
- Clients entreprise
- Licences perpétuelles
- Partenaires stratégiques

### Clés Temporaires (Trial/Demo)

```python
# 30 jours (Trial)
manager.generate_license_key(days_valid=30, client_name="Demo Client")

# 7 jours (Evaluation)
manager.generate_license_key(days_valid=7, client_name="Eval Client")
```

**Cas d'usage:**
- Période d'essai
- Evaluation des fonctionnalités
- Accès temporaire

### Clés Annuelles (Standard)

```python
# 365 jours (1 an)
manager.generate_license_key(days_valid=365, client_name="Standard Client")

# 730 jours (2 ans)
manager.generate_license_key(days_valid=730, client_name="Long Term Client")
```

**Cas d'usage:**
- Clients standards
- Abonnements annuels
- Contrats à durée limitée

---

## 🔍 Vérification des Licences

### Vérifier une Licence Existante

```powershell
# Lancer le générateur
python generate_licenses.py

# Choisir option 4
Choisissez une option (1-5): 4

# Entrer le chemin du fichier .license
Chemin du fichier de licence: C:\Program Files\SIEM-Dashboard\.license

# Affichage des infos et du statut
```

### Script Python de Vérification

```python
from license_manager import LicenseManager
import json

manager = LicenseManager("C:\\Program Files\\SIEM-Dashboard")

# Charger la licence
license_data = manager.load_license()

if license_data:
    # Vérifier validité
    is_valid, message = manager.is_license_valid(license_data)
    
    # Afficher infos
    info = manager.get_license_info()
    
    print(f"Client: {info['client_name']}")
    print(f"Clé: {info['license_key']}")
    print(f"Statut: {info['status']}")
    print(f"Valide: {'✅ Oui' if info['is_valid'] else '❌ Non'}")
else:
    print("Aucune licence trouvée")
```

---

## 🛠️ Dépannage

### Problème: Client dit "Aucune licence trouvée"

**Diagnostic:**
1. Vérifier le fichier `.license` existe
2. Vérifier son emplacement (même dossier que `.exe`)
3. Vérifier le format du fichier

**Solution:**
```powershell
# Générer une nouvelle clé
python generate_licenses.py

# Sauvegarder
# Envoyer le .license au client
```

### Problème: Client dit "Format de clé invalide"

**Vérifier:**
- Format: `XXXX-XXXX-XXXX-XXXX`
- 4 groupes de 4 caractères
- Caractères: 0-9 et A-F
- Tirets entre les groupes

**Solution:**
```powershell
# Vérifier format
python generate_licenses.py

# Option 4 pour vérifier
Choisissez une option (1-5): 4
```

### Problème: Client dit "Licence expirée"

**Action:**
1. Vérifier la date d'expiration
2. Générer une nouvelle clé
3. Envoyer au client

**Exemple:**
```python
# Générer une nouvelle clé avec plus de validité
manager.generate_license_key(days_valid=365, client_name="Client ABC")
```

### Problème: Client veut changer de licence

**Solution:**
1. Supprimer le fichier `.license`
2. Générer une nouvelle clé
3. Relancer l'application
4. Saisir la nouvelle clé

---

## 📊 Gestion de Parc

### Suivi des Licences Distribuées

**Exemple de registre:**

| Client | Clé | Date Émission | Validité | Statut | Notes |
|--------|-----|---|---|---|---|
| Acme Corp | A1B2-C3D4-E5F6-7890 | 2026-05-03 | 365 jours | Actif | Contrat annuel |
| Global Inc | B2C3-D4E5-F6G7-8901 | 2026-05-03 | 0 jours | Actif | Illimitée |
| Demo Corp | C3D4-E5F6-G7H8-9012 | 2026-05-03 | 30 jours | Expiré | Trial dépassé |

### Automatisation du Suivi

```python
import json
from datetime import datetime
from license_manager import LicenseManager

# Charger les infos
manager = LicenseManager()

# Créer un registre
registry = {
    "generated_licenses": [],
    "date": datetime.now().isoformat()
}

# Ajouter les licences
for i in range(5):
    lic = manager.generate_license_key(365, f"Client {i+1}")
    registry["generated_licenses"].append({
        "client": lic["client_name"],
        "key": lic["license_key"],
        "issued": lic["issued_date"],
        "validity": lic["days_valid"]
    })

# Sauvegarder le registre
with open("license_registry.json", "w") as f:
    json.dump(registry, f, indent=2)

print("✅ Registre créé: license_registry.json")
```

---

## 🔐 Bonnes Pratiques

### Stockage Sécurisé

- ✅ Garder une copie de sauvegarde des clés
- ✅ Stocker dans un emplacement sécurisé
- ✅ Documenter les distributions
- ✅ Vérifier périodiquement les expirations

### Communication avec les Clients

- ✅ Informer avant expiration (30 jours avant)
- ✅ Proposer le renouvellement
- ✅ Fournir instructions claires
- ✅ Offrir support technique

### Audit

- ✅ Tenir à jour le registre des licences
- ✅ Enregistrer les distributions
- ✅ Suivre les renouvellements
- ✅ Documenter les problèmes

---

## 📞 Support Technique

### Pour les Clients

**Problème:** Application dit "No module named license_manager"
**Cause:** Fichier `license_manager.py` manquant
**Solution:** 
1. Télécharger `license_manager.py` depuis le package
2. Placer au même dossier que `SIEM-Dashboard.exe`
3. Redémarrer l'application

**Problème:** Erreur "Permission denied" sur .license
**Cause:** Droits d'accès insuffisants
**Solution:**
1. Lancer en tant qu'administrateur
2. Vérifier les droits du dossier
3. Créer `.license` manuellement avec les bonnes permissions

---

## 📚 Ressources

- **LICENSE_MANAGEMENT.md** - Documentation technique complète
- **generate_licenses.py** - Générateur de clés
- **license_manager.py** - Module de gestion
- **test_license_system.py** - Tests du système

---

## ✅ Checklist Administrateur

- [ ] Installer Python 3.x
- [ ] Placer les fichiers de licence dans le package
- [ ] Générer les premières clés de démo
- [ ] Tester la génération et validation
- [ ] Créer un registre de suivi
- [ ] Former le support technique
- [ ] Documenter la procédure interne
- [ ] Mettre en place la communication client

---

**Version**: 1.0  
**Date**: 3 mai 2026  
**Statut**: ✅ Opérationnel

Vous êtes prêt à gérer les licences SIEM Dashboard! 🚀