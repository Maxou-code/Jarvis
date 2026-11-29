# Développement

## Préparer l'environnement

Activez l'environnement virtuel depuis la racine :

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Lancez l'application avec `python main.py`.

## Tests disponibles

La suite unittest peut être exécutée depuis la racine :

```powershell
python -m unittest discover -s Tests -t . -v
```

Pour un test ciblé :

```powershell
python -m unittest Tests.test_engineering -v
python -m unittest Tests.test_agent -v
python -m unittest Tests.test_conversations -v
python -m unittest Tests.test_charts -v
```

## Vérification syntaxique

```powershell
python -m compileall -q main.py config.py prompts.py Core Tools UI Tests
```

## Structure attendue

- `main.py` : démarrage et boucle PyQt ;
- `config.py` : constantes et chemins ;
- `prompts.py` : consignes modèles ;
- `Core/` : agent, stockage, chemins et dispatcher ;
- `Tools/` : implémentations locales ;
- `UI/` : interface utilisateur ;
- `Tests/` : tests unitaires ;
- `Docs/` : documentation.

Les anciens scripts `Jarvis.py` et `Jarvis-Interface*.py` ne doivent pas être
utilisés comme base d'extension tant qu'ils restent présents comme variantes
historiques. La structure modulaire sous `main.py` est celle documentée ici.

## Ajouter un outil

1. Ajouter l'implémentation dans `Tools/`.
2. Ajouter sa définition dans `Tools/schemas.py`.
3. Importer et enregistrer la fonction dans `Core/dispatcher.py`.
4. Ajouter les constantes nécessaires dans `config.py`.
5. Documenter les arguments, sorties et restrictions.
6. Ajouter un test unittest ciblé dans `Tests/`.

Le modèle doit recevoir une description précise des limites de l'outil. Chaque
implémentation doit éviter les chemins non autorisés, les secrets et les effets
destructifs implicites.

## Ajouter une interface

Les composants PyQt se placent dans `UI/`. Les opérations longues doivent être
isolées dans `UI/worker.py` ou dans un autre worker et leurs résultats doivent
transiter par des signaux Qt.

Ne bloquez pas la boucle principale avec une requête Ollama, un script long ou
une opération réseau. Utilisez les callbacks existants pour la réflexion, les
tokens, les événements d'outil et l'état de réponse.
