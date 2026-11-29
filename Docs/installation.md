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
- CadQuery est facultatif et sert à construire des solides paramétriques.
- `pypdf`, `python-docx` et `openpyxl` sont facultatifs pour lire PDF, DOCX et XLSX.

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

## Dépendances facultatives

```powershell
python -m pip install cadquery
python -m pip install pypdf python-docx openpyxl
python -m pip install ddgs pyperclip
```

Sans `ddgs`, la recherche Web DuckDuckGo n'est pas disponible. L'application
peut être lancée avec des fonctions optionnelles absentes ; elles échoueront
avec un message explicite ou resteront indisponibles selon leur intégration.
