# Architecture

## Vue générale

```text
main.py
  └── UI.main_window.JarvisWindow
        ├── UI.worker.AgentWorker
        ├── Core.conversations.ConversationStore
        ├── UI.markdown_view
        ├── UI.preview_panel
        └── UI.viewer3d
              └── Core.agent.ask_jarvis
                    ├── Ollama /api/chat
                    ├── Core.dispatcher.execute_tool
                    └── Tools/*
```

## Couche principale

| Fichier ou dossier | Responsabilité |
|---|---|
| `main.py` | DPI Windows, QApplication, fenêtre principale |
| `config.py` | Configuration statique, workspace et limites |
| `prompts.py` | Prompt système et consignes du mode ingénieur |
| `Core/agent.py` | Contexte, streaming Ollama, récupération et boucles d'outils |
| `Core/dispatcher.py` | Enregistrement des fonctions et normalisation des arguments |
| `Core/conversations.py` | CRUD SQLite et historique des conversations |
| `Core/paths.py` | Chemins sûrs et dossiers autorisés |
| `Tools/` | Implémentations locales des outils |
| `UI/` | Interface, threads, rendu Markdown, pièces jointes et visualisation |
| `Docs/` | Documentation utilisateur et technique |

## Cycle de conversation

1. `JarvisWindow` crée ou charge une conversation dans SQLite.
2. `AgentWorker` exécute la demande dans un thread afin de ne pas bloquer PyQt.
3. `Core.agent.ensure_system_prompt` fusionne une première fois le SYSTEM du
   Modelfile Ollama avec les consignes de JARVIS.
4. `stream_chat` envoie les messages, active le streaming et récupère contenu,
   réflexion et appels d'outils.
5. Pour chaque appel, `normalize_tool_arguments` valide le format puis
   `execute_tool` lance la fonction correspondante.
6. Le résultat JSON est ajouté au contexte avec `role=tool`.
7. JARVIS peut effectuer plusieurs cycles outil/modèle, jusqu'à
   `MAX_TOOL_ROUNDS`.
8. `AgentWorker` notifie l'interface à chaque fragment, événement d'outil,
   réflexion ou fin de tâche.

Une réponse en streaming n'est pas considérée comme complète sans le traitement
des tool calls ou une réponse finale valide.

## Persistance

Les conversations sont stockées dans une table SQLite avec un identifiant UUID,
un titre, les messages sérialisés en JSON et les horodatages. Le titre est créé
avec le premier message utilisateur jusqu'à ce qu'il soit verrouillé par une
renommage explicite.

La base de connaissances est indépendante et stockée dans `jarvis_knowledge.sqlite3`.
Elle contient des titres, contenus, tags et horodatages.

## Interface

La fenêtre principale utilise plusieurs vues spécialisées :

- `MarkdownMessage` pour les bulles ;
- `MarkdownWebView` pour du Markdown rendu avec Markdown-It et Pygments ;
- `PreviewPanel` pour les pièces jointes ;
- `ChartView` pour les graphiques ;
- `Viewer3D` pour les STL et les surfaces PyVista ;
- `AgentWorker` pour conserver l'interface réactive.

Les contrôles relèvent de PyQt6 tandis que les visualisations sont intégrées à
des widgets Qt dédiés.
