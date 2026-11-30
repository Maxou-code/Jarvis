# Crédits et ressources tierces

JARVIS utilise plusieurs bibliothèques et ressources open source ou gratuites.
Les licences propres à chaque ressource s'appliquent en complément de la licence
de JARVIS.

## Font Awesome

L'interface utilise des fichiers SVG de Font Awesome Free pour les boutons,
indicateurs et actions visuelles. Les icônes se trouvent dans `Icons/` :

- ajout et fermeture ;
- pièces jointes ;
- envoi ;
- arrêt ;
- réflexion et mode ingénieur ;
- copie, téléchargement, ouverture et aperçu ;
- curseur de chargement ;
- actions 3D.

Les commentaires SVG inclus indiquent leur provenance et leur version. Les
fichiers distribués avec JARVIS portent les mentions `Font Awesome Free`,
`@fontawesome`, le copyright `Fonticons, Inc.` et la licence Free.

Font Awesome est une marque de Fonticons, Inc. Son utilisation dans JARVIS ne
signifie pas une affiliation ou une approbation par Fonticons, Inc.

Pour les fichiers SVG fournis dans le dépôt, vérifiez les commentaires et les
conditions actuelles sur :

- [Font Awesome](https://fontawesome.com/)
- [Licence Font Awesome Free](https://fontawesome.com/license/free)

Conservez les mentions de licence lors de l'ajout ou du remplacement d'icônes.
Ne modifiez pas les règles de licence du projet tiers.

## Dépendances Python

Toutes les dépendances Python sont listées dans `requirements.txt`. Elles
couvrent PyQt6 et PyQt6-WebEngine pour l'interface, Requests pour les API HTTP,
PyAutoGUI, mss et Pillow pour le bureau, winotify pour les notifications,
Markdown-It-py et Pygments pour le rendu, NumPy et PyVista pour les
visualisations 3D, CadQuery pour la modélisation paramétrique, `ddgs` pour la
recherche DuckDuckGo, `pyperclip` pour le collage du texte et `pypdf`,
`python-docx` et `openpyxl` pour lire les pièces jointes PDF, DOCX et XLSX.
Les noms d'import Python peuvent différer des noms des paquets PyPI ; leur
correspondance est indiquée dans [`installation.md`](installation.md).

Ollama est un logiciel externe et n'est pas un paquet Python déclaré dans
`requirements.txt`.
