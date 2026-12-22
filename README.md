# Equilibre - site de téléchargement

Site statique d'une page présentant l'application **Equilibre** (comptabilité personnelle hors ligne
pour Android) et proposant le téléchargement de l'APK.

## Contenu

```
index.html              page d'accueil et bouton de téléchargement
confidentialite.html    politique de confidentialité
assets/                 logo, favicon, image de partage, captures d'écran
```

## Mise en ligne avec GitHub Pages

1. Créez un dépôt, par exemple `equilibre`, et poussez ces fichiers à la racine.
2. Dans le dépôt : **Settings → Pages**.
3. *Source* : **Deploy from a branch**. *Branch* : `main`, dossier `/ (root)`. Enregistrez.
4. Après une ou deux minutes, le site est en ligne sur `https://melangloirebemba-sudo.github.io/equilibre/`.

## Publier l'APK

L'APK ne se met **pas** dans le dépôt : il se publie dans une *Release*.

1. Onglet **Releases → Draft a new release**.
2. *Tag* : `v1.0.0`. *Title* : `Equilibre 1.0.0`.
3. Glissez `equilibre.apk`, `equilibre-32bits.apk` et `equilibre-complet.apk` dans la zone **Attach binaries**,
   avant de publier.
4. **Publish release**.

Le lien permanent vers la dernière version devient :

```
https://github.com/melangloirebemba-sudo/equilibre/releases/latest/download/equilibre.apk
```

## Mise à jour automatique du site

À chaque release publiée ou modifiée, `.github/workflows/site-nouveautes.yml` réécrit dans `index.html`
la version, la taille, la date et la partie « Nouveautés ». Comptez une à trois minutes.

Le contenu vient de la description de la release. Écrivez-la ainsi :

```
## Nouveautés
- **Titre court** : une ou deux phrases.

## Corrections
- **Titre court** : une ou deux phrases.

## Quel fichier choisir
(à partir d'ici, rien n'est repris sur le site)
```

Le même robot crée `version.json` et le joint à la release. L'application le lit pour proposer les mises à
jour : ne le supprimez pas.

Pour relancer à la main : onglet **Actions → Nouveautés du site → Run workflow**.
Les captures d'écran et les autres textes du site restent à changer à la main.

## À personnaliser avant publication

- Les captures d'écran sont dans `assets/ecran-1.jpg` à `ecran-6.jpg` : remplacez-les à chaque nouvelle version marquante.

## Conseils

- Nommez toujours le fichier `equilibre.apk`, pour que le lien `latest/download` reste valable.
- Signez chaque version avec **la même clé**, sinon les mises à jour échoueront.
- `flutter build apk --split-per-abi` réduit fortement la taille ; publiez alors la variante `arm64-v8a`.
