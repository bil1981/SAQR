# Copier cette solution de dev vers un dépôt GitHub daté

Ce guide explique comment copier l'état actuel du projet (`SAKAR`) vers un nouveau
dépôt GitHub nommé `SAQR_DDMMYYYY`, où `DDMMYYYY` est la date du jour
(ex. `SAQR_23062026` pour le 23 juin 2026). C'est utile pour garder une copie
horodatée du code en plus du dépôt de développement principal.

> Le dépôt de dev actuel reste relié à `origin` → `https://github.com/bil1981/SAQR.git`.
> Ce guide ne le modifie pas : il ajoute juste une destination supplémentaire.

## 0) Prérequis

- `git` installé et authentifié sur GitHub (via `gh auth login`, une clé SSH, ou un
  token personnel).
- Le nouveau dépôt `SAQR_DDMMYYYY` doit exister sur GitHub (vide, sans README) avant
  l'étape 3. Crée-le sur https://github.com/new ou via la CLI `gh` (étape 1).

## 1) Créer le dépôt daté sur GitHub

Remplace `DDMMYYYY` par la date du jour (ex. `23062026`).

```bash
# Avec la CLI gh (recommandé)
gh repo create bil1981/SAQR_DDMMYYYY --private --description "Copie datée de SAQR"
```

Sans `gh`, crée le dépôt vide manuellement depuis https://github.com/new
(nom : `SAQR_DDMMYYYY`, sans README/license pour éviter un conflit d'historique).

## 2) Vérifier l'état local et committer les changements en cours

Le dépôt a actuellement des fichiers modifiés/non suivis non commités. Vérifie et
commite avant de copier, sinon la copie ne contiendra pas ce travail en cours :

```bash
cd /home/vboxuser/Documents/SAKAR
git status
git add <fichiers concernés>
git commit -m "Description du travail en cours"
```

> Ne commite jamais `.env`, `certs/`, des clés privées ou des licences — ils sont
> déjà exclus via `.gitignore`. Vérifie avec `git status` qu'aucun secret n'apparaît
> avant de pousser publiquement.

## 3) Ajouter le nouveau dépôt comme remote secondaire et pousser

```bash
cd /home/vboxuser/Documents/SAKAR
git remote add dated https://github.com/bil1981/SAQR_DDMMYYYY.git
git push dated main
```

Le remote `origin` continue de pointer vers `SAQR.git` ; `dated` est juste une
destination supplémentaire pour cette copie horodatée.

Pour vérifier les remotes configurés :

```bash
git remote -v
```

Pour retirer le remote temporaire une fois la copie faite (optionnel) :

```bash
git remote remove dated
```

## 4) Alternative : copie complète sans lien avec l'historique git local

Si tu veux un dépôt totalement indépendant (sans configurer de remote sur ce
poste), fais un clone miroir puis pousse-le vers la nouvelle URL :

```bash
git clone --mirror https://github.com/bil1981/SAQR.git SAQR_mirror
cd SAQR_mirror
git push --mirror https://github.com/bil1981/SAQR_DDMMYYYY.git
cd ..
rm -rf SAQR_mirror
```

Cette méthode copie tout l'historique et toutes les branches/tags du dépôt distant
`origin` (donc seulement ce qui est déjà poussé — committe et pousse vers `origin`
avant si besoin).

## 5) Vérification

Ouvre `https://github.com/bil1981/SAQR_DDMMYYYY` et confirme que les fichiers et
l'historique attendus sont bien présents.
