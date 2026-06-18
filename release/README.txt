SIEM Dashboard - Direct Launcher
==================================

CONFIGURATION
=============

Editez le fichier db_config.json avec vos parametres PostgreSQL:

  "database": {
    "host": "localhost ou IP du serveur",
    "port": "5432",
    "name": "db_poc_sakar",
    "user": "postgres",
    "password": "votre_mot_de_passe",
    "schema": "public",
    "table": "p_c_data_all"
  }

UTILISATION
===========

1. Double-cliquez sur SIEM-Dashboard-Direct.exe
2. L'application charge automatiquement les parametres depuis db_config.json
3. Cree un fichier .env interne
4. Demarrage du serveur Flask
5. Le navigateur s'ouvre sur http://127.0.0.1:5000

REQUIREMENTS
============

- PostgreSQL accessible sur le reseau (host et port configures)
- Port 5000 disponible sur la machine
- Navigateur web (Firefox, Chrome, Edge, etc.)

AIDE
====

Si le dashboard ne s'affiche pas:
- Verifiez que PostgreSQL est en cours d'execution
- Verifiez les parametres dans db_config.json
- Verifiez la connexion reseau vers PostgreSQL
- Consultez les logs (fenetre console qui peut s'afficher)

Fichiers fournis
================

- SIEM-Dashboard-Direct.exe : Executable principal (12.6 MB)
- db_config.json : Fichier de configuration (modifiez avec vos parametres)
- README.txt : Ce fichier

Version
=======

SIEM Dashboard 1.0 - May 2026
