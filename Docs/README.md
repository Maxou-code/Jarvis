# Documentation JARVIS

Cette section décrit l'installation, le fonctionnement interne et les limites de
JARVIS. Le [README principal](../README.md) reste le point d'entrée rapide.

## Parcourir la documentation

| Page | Contenu |
|---|---|
| [Installation](installation.md) | Prérequis Windows, environnement Python, Ollama et modèles |
| [Configuration](configuration.md) | Modèle, URL, workspace, limites et variables d'environnement |
| [Architecture](architecture.md) | Cycles de requête, couches applicatives, persistance et interface |
| [Outils](tools.md) | Catalogue, conventions de retour et restrictions des outils |
| [Sécurité](security.md) | Fichiers, Python, bureau, réseau, données locales et confirmations |
| [Développement](development.md) | Tests, vérifications, conventions et maintenance |
| [CadQuery](cadquery.md) | Construction de pièces paramétriques et export STL |
| [Mode ingénieur](engineering.md) | Calcul, ODE, graphiques, CAO et rapports techniques |
| [Crédits](credits.md) | Dépendances et ressources graphiques tierces |

## Résumé du fonctionnement

1. `main.py` initialise PyQt6 et ouvre `UI.main_window.JarvisWindow`.
2. L'interface envoie le message à `UI.worker.AgentWorker`.
3. `Core.agent.ask_jarvis` construit le contexte et contacte Ollama en streaming.
4. Les appels de fonctions demandés par le modèle sont exécutés via
   `Core.dispatcher.execute_tool`.
5. Les résultats sont remis au modèle dans le contexte de la conversation.
6. Les réponses, graphiques, pièces jointes et modèles 3D sont rendus dans
   l'interface et les conversations sont sauvegardées dans SQLite.

Toutes les valeurs techniques doivent être vérifiées. JARVIS automatise des
actions locales ; il ne remplace pas un logiciel spécialisé ni une validation humaine.
