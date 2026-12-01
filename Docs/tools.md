# Catalogue des outils

Les outils sont décrits dans `Tools/schemas.py` et enregistrés dans
`Core/dispatcher.py`. Le modèle choisit les appels à effectuer ; le dispatcher
ne garantit pas qu'un modèle les utilisera correctement.

## Date, calcul et ingénierie

| Outil | Entrées principales | Sortie |
|---|---|---|
| `get_current_datetime` | Aucune | Date, heure locale et fuseau |
| `calculate` | Expression | Résultat ou erreur |
| `solve_linear_system` | Matrice carrée et vecteur | Solution, résidu et statut |
| `simulate_ode` | Équations, valeurs initiales, intervalle | Séries temporelles et contrôle |
| `create_technical_report` | Sections du rapport | Fichier Markdown |

## Fichiers et connaissances

| Outil | Entrées principales | Sortie |
|---|---|---|
| `create_file` | Chemin relatif, contenu | Fichier créé |
| `create_folder` | Chemin relatif | Dossier créé |
| `read_file`, `write_file`, `open_file` | Chemin relatif | Lecture, écriture ou ouverture |
| `open_workspace` | Aucune | Explorateur Windows |
| `list_managed_files` | Alias de dossier | Arborescence immédiate |
| `read_managed_file`, `write_managed_file` | Alias/chemin, contenu | Lecture ou création |
| `backup_config`, `restore_config` | Source, destination ou nom | Sauvegarde/restauration |
| `knowledge_save` | Titre, contenu, tags | Entrée persistante |
| `knowledge_search`, `knowledge_list` | Requête ou limite | Résultats SQLite |

## Visualisation et CAO

| Outil | Sortie |
|---|---|
| `plot_chart` | Graphique natif en lignes ou barres |
| `plot_function` | Courbes interactives y=f(x), export PNG |
| `plot_surface` | Surface 3D PyVista, export PNG |
| `create_3d_model` | Modèle STL depuis un script CadQuery |
| `read_cadquery_guide` | Documents Markdown de `DocsCADQuery/` |

Les expressions mathématiques utilisent des évaluateurs restreints, pas du code
Python arbitraire. Les détails des plages et expressions sont documentés dans
`Tools/schemas.py`.

## Internet, Python et bureau

| Domaine | Outils |
|---|---|
| Internet | `web_search` |
| Python | `run_python`, `list_python_packages` |
| Applications | `list_installed_apps`, `get_open_windows`, `open_app` |
| Vision | `capture_screen` |
| Souris | `move_mouse`, `click_mouse`, `mouse_down`, `mouse_up`, `drag_mouse`, `scroll_mouse`, `release_all_mouse_buttons` |
| Clavier | `type_text`, `press_key`, `hotkey` |
| Notifications | `notify_user` |

## Format des résultats

`execute_tool` encapsule normalement les résultats dans :

```json
{
  "success": true,
  "tool": "nom_de_loutil",
  "result": {}
}
```

En cas d'échec :

```json
{
  "success": false,
  "tool": "nom_de_loutil",
  "error_type": "TypeErreur",
  "error": "Description",
  "traceback": "Détail technique limité"
}
```

Les erreurs sont renvoyées au modèle afin qu'il puisse corriger ses arguments
ou choisir une autre méthode. Les détails techniques restent aussi disponibles
dans l'interface.
