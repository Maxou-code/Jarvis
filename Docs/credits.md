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

## Dépendances principales

JARVIS utilise notamment :

- PyQt6 et PyQt6-WebEngine pour l'interface ;
- Ollama pour l'inférence locale ;
- Requests pour les API HTTP ;
- PyAutoGUI, mss et Pillow pour l'écran et les actions bureau ;
- Markdown-It-py et Pygments pour le rendu Markdown et la coloration ;
- NumPy et PyVista pour les graphiques et visualisations 3D ;
- CadQuery pour la modélisation paramétrique facultative ;
- DuckDuckGo Search (`ddgs`) pour la recherche Web facultative ;
- PyPDF, python-docx et openpyxl pour les pièces jointes facultatives.

Consultez `requirements.txt` pour la liste déclarée des dépendances.
