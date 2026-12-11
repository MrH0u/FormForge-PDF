# Formulaires à partir de documents scannés

Outil local (Python + navigateur) pour transformer un document papier scanné en **PDF remplissable** :
vous placez visuellement les zones de texte, les utilisateurs les remplissent dans le navigateur, puis impriment le document complété.

Tout fonctionne hors connexion après installation. Aucun compte, aucun service en ligne.

## Principe

```
Papier → scan (PDF ou image) → images/ → editeur_champs.html → champs.json
      → generer.py → formulaire_remplissable.pdf → remplir.html → impression
```

## Prérequis

- Python 3.12 (un environnement virtuel `.venv` est déjà présent dans ce dossier).
- Un navigateur récent (Chrome, Edge, Firefox).
- Un scanner ou l'application de scan de votre imprimante, qui exporte en PDF ou en image.

Si l'environnement virtuel est absent ou si vous avez mis à jour `requirements.txt` :

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
```

## Procédure

### 1. Scanner le document

Scannez vos feuilles en **PDF** ou en **image** (JPG/PNG/TIFF). Une résolution de 150 à 300 dpi donne de bons résultats.

### 2. Préparer les pages

Depuis ce dossier :

```powershell
.\.venv\Scripts\python preparer.py "C:\chemin\vers\mon_scan.pdf" images
```

- Accepte un PDF **multipages** ou une seule image.
- Crée le dossier `images/` avec `page-001.png`, `page-002.png`, … et un `manifest.json`.
- Le dossier est vidé puis reconstruit à chaque appel : ne rangez rien d'autre dedans.

### 3. Placer les zones de texte

Ouvrez **`editeur_champs.html`** dans le navigateur (double-clic sur le fichier).

1. Cliquez sur **Choisir les pages** et sélectionnez les PNG de `images/` **dans l'ordre**.
2. Sur chaque page, tracez une zone en maintenant le bouton de la souris.
   Pour un tableau, renseignez **Lignes / Colonnes** et les **En-têtes**, cliquez sur **Dessiner le tableau**,
   puis tracez le cadre du tableau : une zone est créée automatiquement dans chaque cellule
   (les cellules sont sélectionnées ensemble, ce qui permet de les aligner).
3. Cliquez sur une zone pour modifier son libellé, son type (texte ou zone multiligne), sa taille de police, son caractère obligatoire et sa valeur par défaut.
4. Déplacez une zone par glisser-déposer, redimensionnez-la via son coin inférieur droit, supprimez-la avec `Suppr`.
5. Pour travailler sur plusieurs zones : `Ctrl/⌘ + clic` sur chaque zone (ou `Ctrl/⌘ + A` pour tout prendre).
   Vous pouvez alors les déplacer toutes ensemble par glisser-déposer ou via la poigne de redimensionnement, et utiliser :
   - **Aligner les zones** : gauche / centre / droite, haut / centre / bas, répartition horizontale ou verticale
     (les zones doivent être sur la même page) ;
   - **Position & taille** : saisir des valeurs exactes en % (X, Y, largeur, hauteur) et les appliquer à toute la
     sélection, ou utiliser les décalages (déplacer / redimensionner de). Les champs Type, Taille de police, Champ
     obligatoire et Valeur par défaut s'appliquent aussi à toute la sélection.
6. Cliquez sur **Exporter champs.json** et enregistrez le fichier **dans ce dossier** (à côté de `images/`).
7. Cliquez sur le bouton vert **Générer le PDF remplissable** : le PDF est téléchargé directement,
   sans passer par la ligne de commande (les champs sont transparents, comme avec `generer.py`).

Vous pouvez rouvrir un `champs.json` existant avec **Reprendre une configuration** pour le corriger.

### 4. Générer le PDF remplissable

```powershell
.\.venv\Scripts\python generer.py --champs champs.json -o formulaire_remplissable.pdf
```

Le PDF obtenu contient le scan en fond et de vrais champs de formulaire PDF (AcroForm).
Les zones sont **transparentes** : ni fond coloré ni bordure n'est imprimé, seul le texte saisi apparaît sur le document.
(Les rectangles bleus dans `editeur_champs.html` servent uniquement au positionnement.)
Ce PDF peut aussi être rempli directement dans Adobe Reader, Edge ou Chrome.

### 5. Remplir et imprimer

Ouvrez **`remplir.html`** dans le navigateur, déposez `formulaire_remplissable.pdf`, remplissez les champs, puis :

- **Imprimer le document** : ouvre le PDF complété dans un nouvel onglet et lance l'impression ;
- **Télécharger le PDF rempli** : enregistre le document complété.

## Exemple prêt à l'emploi

Le dossier `exemples/` contient un faux scan et sa configuration :

```powershell
.\.venv\Scripts\python creer_exemple.py
.\.venv\Scripts\python preparer.py exemples\document_exemple.pdf exemples\images
.\.venv\Scripts\python generer.py --images exemples\images --champs exemples\champs_exemple.json -o exemples\formulaire_exemple.pdf
```

Ouvrez ensuite `remplir.html` et chargez `exemples/formulaire_exemple.pdf`.

## Format de `champs.json`

Les coordonnées sont **normalisées** : `0` = bord gauche/haut de la page, `1` = bord droit/bas. Elles ne dépendent donc pas de la résolution du scan.

```json
{
  "titre": "Fiche d'inscription",
  "champs": [
    {
      "page": 1,
      "nom": "champ_1",
      "libelle": "Nom",
      "type": "texte",
      "obligatoire": false,
      "valeur": "",
      "x": 0.2185,
      "y": 0.1330,
      "largeur": 0.4873,
      "hauteur": 0.0309,
      "taille_police": 12
    }
  ]
}
```

- `page` : numéro de page (commence à 1).
- `nom` : identifiant unique du champ (généré automatiquement, sans espace).
- `libelle` : texte affiché dans `remplir.html`.
- `type` : `texte` ou `multiline`.
- `taille_police` : facultative ; calculée automatiquement depuis la hauteur de la zone si absente.

## Dépannage

| Symptôme | Solution |
|---|---|
| L'éditeur affiche « Aucune zone » alors que le PDF a des champs | Vérifiez que le PDF provient bien de `generer.py` et contient des champs texte. |
| Les accents ne s'affichent pas dans le PDF rempli | La police standard utilisée est Helvetica (WinAnsi) : elle couvre le français, mais pas les caractères hors latin (cyrillique, arabe, etc.). |
| L'impression ne démarre pas | Autorisez les fenêtres surgissantes, ou téléchargez le PDF et imprimez-le depuis votre lecteur PDF. |
| `generer.py` signale un nom de champ dupliqué | Réouvrez `champs.json` dans l'éditeur et corrigez les `nom`. |
| La zone ne tombe pas au bon endroit | Vérifiez que les pages ont été chargées dans le bon ordre dans l'éditeur, puis réexportez `champs.json`. |

## Fichiers

- `preparer.py` — PDF/image → pages PNG + manifeste.
- `editeur_champs.html` — positionnement visuel des zones, export JSON.
- `generer.py` — PNG + JSON → PDF avec champs AcroForm.
- `remplir.html` — remplissage et impression dans le navigateur.
- `vendor/pdf-lib.min.js` — bibliothèque JavaScript incluse (pdf-lib 1.17.1, licence Apache 2.0).
- `creer_exemple.py` — génère le document de démonstration.
