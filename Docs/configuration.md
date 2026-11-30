# Configuration

## Paramètres principaux

Les principaux réglages sont définis dans `config.py`.

| Variable | Valeur par défaut | Rôle |
|---|---|---|
| `MODEL` | `Jarvis-3.5` | Nom exact du modèle Ollama |
| `URL` | `http://localhost:11434/api/chat` | Endpoint de chat |
| `WORKSPACE` | `%USERPROFILE%\Jarvis_Workspace` | Racine des sorties locales |
| `ENGINEERING_MODE_DEFAULT` | `True` | État initial du bouton ingénieur |
| `THINK_ENABLED` | `True` | État initial de la réflexion |
| `MODEL_OUTPUT_TO_CONSOLE` | `False` | Affiche le texte généré par le modèle dans la console |
| `MAX_HISTORY_MESSAGES` | `36` | Messages conservés dans le contexte |
| `MAX_TOOL_ROUNDS` | `50` | Cycles maximums outil/modèle |
| `MAX_PYTHON_SECONDS` | `30` | Durée maximale d'un script Python |
| `MAX_PYTHON_OUTPUT` | `20 000` | Sortie Python maximale |
| `MAX_SCRIPT_SIZE` | `50 000` | Taille maximale d'un script Python |
| `MAX_PYTHON_3D_MODEL_SECONDS` | `600` | Durée maximale de création 3D |
| `MAX_FILE_SIZE` | `1 000 000` | Taille maximale pour certaines lectures |
| `SURFACE_RESOLUTION_DEFAULT` | `301` | Résolution initiale des surfaces |

Les constantes complètes sont disponibles dans `config.py` et peuvent être
ajustées pour la machine.

## Fichiers locaux

Le workspace contient notamment :

- `conversations.sqlite3` : historique des conversations ;
- `jarvis_knowledge.sqlite3` : connaissances persistantes ;
- `jarvis_config.json` : alias des dossiers explicitement autorisés ;
- `backups/` : sauvegardes de fichiers ;
- `models/` : fichiers STL générés ;
- `reports/` : rapports Markdown ;
- fichiers temporaires du runner.

Le workspace est créé automatiquement au démarrage.

## Dossiers autorisés

Les outils gérés peuvent utiliser les alias suivants :

- `workspace/` : racine de travail de JARVIS ;
- `documents/`, `downloads/`, `desktop/` : dossiers usuels de l'utilisateur ;
- `shared_1/`, `shared_2/`, etc. : dossiers enregistrés depuis l'interface.

Les chemins relatifs sont obligatoires. Les chemins absolus et les remontées
`..` sont rejetés. La liste est persistée dans `jarvis_config.json`.

## Recherche Web

La recherche DuckDuckGo utilise `ddgs` lorsqu'il est installé. Bing et Google
sont supplémentaires et doivent être configurés via les variables d'environnement
du processus :

```powershell
$env:BING_SEARCH_API_KEY = "..."
$env:GOOGLE_SEARCH_API_KEY = "..."
$env:GOOGLE_SEARCH_ENGINE_ID = "..."
python main.py
```

Ne placez pas de clés dans `config.py`, dans le dépôt ou dans la base de connaissances.
