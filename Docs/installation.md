# Installation

## Prérequis

- Windows 10 ou 11.
- Python 3 et `pip`, accessibles depuis PowerShell.
- Ollama installé et démarré.
- Un modèle Ollama prenant en charge les outils ou les appels de fonctions.
- Une connexion Internet uniquement pour les dépendances et la recherche Web.

CadQuery, PyVista, NumPy et les lecteurs de documents ont des rôles distincts :

- PyVista et NumPy sont déclarés dans `requirements.txt` et servent aux surfaces
  et visualisations 3D.
- Les autres dépendances requises couvrent l'interface, le rendu Markdown, les
  requêtes HTTP, les interactions avec le bureau Windows, la recherche Web,
  la CAO et la lecture des documents.
- Toutes les dépendances Python de l'application sont requises et installées
  par `requirements.txt`.

## Installer JARVIS

Depuis la racine du dépôt :

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Si la stratégie PowerShell bloque l'environnement virtuel uniquement pour la
session courante :

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## Installer Ollama et créer un modèle

Vérifiez Ollama :

```powershell
ollama list
ollama serve
```

Créez le modèle par défaut :

```powershell
ollama pull qwen3.5:9b
ollama create Jarvis-3.5 -f .\Jarvis-3.5
```

Variante plus volumineuse :

```powershell
ollama pull qwen3.8:27b
ollama create Jarvis-3.8 -f .\Jarvis-3.8
```

Puis configurez `MODEL = "Jarvis-3.5"` ou `MODEL = "Jarvis-3.8"` dans
`config.py`. Utilisez exactement le nom affiché par `ollama list`.

## Lancer l'application

```powershell
python main.py
```

Le serveur Ollama doit écouter `http://localhost:11434` sauf modification de
`URL` dans `config.py`.

## Correspondance des dépendances

`requirements.txt` contient les dépendances requises par les imports exécutés
par l'application. Les modules de la bibliothèque standard Python et les modules
du projet ne nécessitent pas d'installation séparée. Les imports externes et
leurs noms de paquets PyPI correspondants sont :

| Import Python | Paquet PyPI | Usage |
|---|---|---|
| `PyQt6` | `PyQt6` | Interface |
| `PyQt6.QtWebEngineCore`, `PyQt6.QtWebEngineWidgets` | `PyQt6-WebEngine` | Aperçu Web et Markdown |
| `requests` | `requests` | API Ollama et recherche Web |
| `pyautogui` | `PyAutoGUI` | Interactions avec le bureau |
| `mss` | `mss` | Capture d'écran |
| `PIL` | `Pillow` | Traitement des images |
| `winotify` | `winotify` | Notifications Windows |
| `markdown_it` | `markdown-it-py` | Analyse Markdown |
| `pygments` | `Pygments` | Coloration syntaxique |
| `numpy` | `numpy` | Échantillonnage des surfaces 3D |
| `pyvista` | `pyvista` | Visualisation 3D |
| `cadquery` | `cadquery` | Construction de solides paramétriques |
| `ddgs` | `ddgs` | Recherche DuckDuckGo |
| `pyperclip` | `pyperclip` | Collage du texte saisi |
| `pypdf` | `pypdf` | Extraction du texte des PDF |
| `docx` | `python-docx` | Extraction du texte des DOCX |
| `openpyxl` | `openpyxl` | Extraction du contenu des XLSX |
| `PyQt6.sip` | `pyqt6-sip` | Support SIP de PyQt6 |
