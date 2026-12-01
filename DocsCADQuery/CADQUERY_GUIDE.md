# Guide CadQuery pour Jarvis

## 1. Objectif

Ce guide définit les règles à suivre pour créer des pièces avec `create_3d_model`. CadQuery construit des solides paramétriques à partir de scripts Python.

Le but est de produire une géométrie :
- conforme à la demande et aux dimensions connues ;
- lisible et paramétrique ;
- valide géométriquement ;
- suffisamment simple pour être exécutée et déboguée ;
- adaptée à l'usage annoncé, sans prétendre garantir une résistance mécanique ou une fabricabilité qui n'a pas été vérifiée.

## 2. Contrat de l'outil

- `cq` est déjà importé dans le script. Ne pas réimporter CadQuery.
- Toutes les dimensions géométriques sont en millimètres.
- Le script doit être autonome et finir par affecter le résultat à `model`, sous forme de `cq.Workplane` ou de `cq.Shape`.
- Jarvis exporte automatiquement `model` en STL dans `Jarvis_Workspace/models/`. Ne pas appeler `cq.exporters.export` et ne pas créer le STL soi-même.
- Le script est limité à 30 Ko et son exécution à 600 secondes.
- Ne pas utiliser de réseau, de fichiers externes ou de dépendances non garanties par l'environnement d'exécution.
- Éviter les boucles coûteuses, les calculs numériques disproportionnés et les opérations booléennes inutilement complexes.
- Donner des dimensions explicites et cohérentes. Si une cote ou une hypothèse fonctionnelle manque, demander une précision ou identifier clairement l'hypothèse.
- Ne jamais prétendre qu'une pièce est mécaniquement sûre, conforme à une norme ou prête à fabriquer sur la seule base de la validité du solide.

### Exemple minimal

```python
length = 40
width = 30
thickness = 8

# La base repose sur XY : Z va de 0 à thickness.
model = cq.Workplane("XY").box(
    length, width, thickness,
    centered=(True, True, False)
)
```

Par défaut, `box` est centré autour de l'origine sur les trois axes. `centered` permet de choisir ce comportement axe par axe.

## 3. Clarifier la demande avant de modéliser

Extraire les informations disponibles :
- fonction de la pièce ;
- encombrement global ;
- dimensions et unités ;
- épaisseurs, diamètres, rayons et profondeurs ;
- positions et entraxes ;
- symétries ;
- interfaces avec d'autres pièces ;
- procédé de fabrication envisagé ;
- niveau de précision attendu.

Classer les données en trois catégories :
1. **Données fournies** : explicitement indiquées par l'utilisateur.
2. **Hypothèses de modélisation** : choix nécessaires pour produire une forme, à signaler.
3. **Données inconnues bloquantes** : demander une précision si elles changent fortement la géométrie ou la fonction.

Ne pas inventer silencieusement une cote fonctionnelle, une tolérance, un ajustement ou une caractéristique de sécurité.

Si l'utilisateur demande un concept visuel, des proportions raisonnables peuvent être choisies, mais les hypothèses doivent être annoncées.

## 4. Repères, esquisses et unités

- Les plans usuels sont `"XY"`, `"XZ"` et `"YZ"`.
- Une esquisse est construite sur le plan choisi ; son extrusion suit la normale du plan.
- `.rect(longueur, largeur)` prend les dimensions complètes du rectangle.
- `.circle(rayon)` prend un rayon.
- `.hole(diametre)` prend un diamètre.
- `.box(x, y, z)` prend longueur, largeur, hauteur.
- `.cylinder(hauteur, rayon)` prend hauteur puis rayon.
- `.faces(">Z").workplane()` crée un plan de travail à partir de la face supérieure sélectionnée. Les coordonnées se rapportent à ce plan local.
- Les sélecteurs directionnels courants sont `">Z"`, `"<Z"` et `"|Z"`. Ils peuvent sélectionner plusieurs éléments.
- Ne pas supposer que le centre d'un plan de travail est le centre global de la pièce.
- Vérifier le sens de l'axe normal avant une extrusion, une coupe ou une révolution.

### Exemple de base

```python
plate = cq.Workplane("XY").rect(40, 30).extrude(8)
boss = cq.Workplane("XY").circle(8).extrude(12)

plate_with_hole = plate.faces(">Z").workplane().hole(5)

block = cq.Workplane("XY").box(40, 30, 20)
blind_hole = block.faces(">Z").workplane().hole(5, depth=12)
```

## 5. Construire, ajouter et retirer de la matière

- `.extrude(hauteur)` extrude une esquisse.
- `.union(autre)` fusionne des volumes qui se rencontrent ou se chevauchent.
- `.cut(outil)` retire un volume.
- `.intersect(autre)` conserve l'intersection des volumes.
- `.hole(diametre)` crée un trou depuis un plan de travail sur une face ; sans profondeur, le trou traverse la matière selon le comportement de l'API.
- `.cutBlind(-profondeur)` crée une poche depuis une esquisse. Le signe dépend de l'orientation du plan de travail.
- Éviter les contacts uniquement par un point ou une arête, les faces exactement coplanaires dans les booléens délicats et les volumes presque tangents.
- Pour fusionner des éléments, prévoir une pénétration géométrique positive lorsque cela correspond à l'intention de conception.

### Exemple de poche

```python
length = 60
width = 40
thickness = 12
pocket_length = 24
pocket_width = 16
pocket_depth = 5

model = (
    cq.Workplane("XY")
    .box(length, width, thickness)
    .faces(">Z")
    .workplane()
    .rect(pocket_length, pocket_width)
    .cutBlind(-pocket_depth)
)
```

## 6. Répétitions et perçages

Utiliser des variables pour calculer les positions. Vérifier les distances au bord, les entraxes et les éventuels chevauchements.

```python
length = 80
width = 50
thickness = 8
inset = 10
hole_diameter = 5

hole_positions = [
    (-length / 2 + inset, -width / 2 + inset),
    ( length / 2 - inset, -width / 2 + inset),
    (-length / 2 + inset,  width / 2 - inset),
    ( length / 2 - inset,  width / 2 - inset),
]

model = (
    cq.Workplane("XY")
    .box(length, width, thickness)
    .faces(">Z")
    .workplane()
    .pushPoints(hole_positions)
    .hole(hole_diameter)
)
```

## 7. Paramétrage et lisibilité

- Déclarer les dimensions principales au début du script.
- Employer des noms explicites avec unités implicites en millimètres.
- Calculer les positions à partir des dimensions maîtresses plutôt que recopier des nombres.
- Séparer les étapes importantes dans des variables intermédiaires (`base`, `boss`, `body`, `drilled_body`).
- Éviter les nombres magiques dispersés.
- Ne pas créer un système de paramètres complexe pour une pièce très simple.
- Garder `model` comme variable finale obligatoire.

Préférer :

```python
body_length = 80
body_width = 50
body_height = 12
hole_diameter = 5

base = cq.Workplane("XY").box(
    body_length, body_width, body_height
)

drilled = (
    base.faces(">Z")
    .workplane()
    .pushPoints([(-20, -15), (20, -15), (-20, 15), (20, 15)])
    .hole(hole_diameter)
)

model = drilled
```

## 8. Sélections et finitions

- `.fillet(rayon)` arrondit les arêtes sélectionnées.
- `.chamfer(distance)` crée un chanfrein.
- Une sélection telle que `.edges("|Z")` peut inclure plusieurs arêtes.
- Vérifier que la sélection correspond à l'intention avant une opération délicate.
- Les congés et chanfreins sont généralement ajoutés après la géométrie principale.
- Si une finition échoue, tester un rayon plus petit, une sélection plus précise ou retirer cette finition si elle n'est pas fonctionnelle.
- Ne pas supprimer une caractéristique explicitement demandée sans le signaler.

## 9. Validation du résultat

Le contrat accepte un `cq.Workplane` ou un `cq.Shape`. Adapter la validation au type réel.

```python
if isinstance(model, cq.Workplane):
    shape = model.val()
elif isinstance(model, cq.Shape):
    shape = model
else:
    raise TypeError("model doit être un cq.Workplane ou un cq.Shape")

if shape is None:
    raise ValueError("Aucune géométrie produite")

if not shape.isValid():
    raise ValueError("La forme CadQuery n'est pas valide")

if shape.Volume() <= 0:
    raise ValueError("La forme n'a pas de volume positif")

solids = shape.Solids()
if len(solids) == 0:
    raise ValueError("Aucun solide détecté")

bbox = shape.BoundingBox()
print("Volume :", shape.Volume(), "mm³")
print("Nombre de solides :", len(solids))
print(
    "Encombrement :",
    bbox.xlen, "x", bbox.ylen, "x", bbox.zlen, "mm"
)
```

Important :
- Un assemblage ou une pièce multi-corps peut contenir plusieurs solides. Ne pas considérer automatiquement `len(solids) > 1` comme une erreur.
- Vérifier que les dimensions de la boîte englobante sont cohérentes avec la demande.
- Une forme valide n'est pas nécessairement correcte fonctionnellement ni fabricable.
- Ne pas remplacer une géométrie invalide par un cube ou une autre forme de secours.

## 10. Méthode de construction recommandée

1. Traduire la demande en dimensions et fonctions.
2. Identifier les inconnues bloquantes et les hypothèses.
3. Choisir un repère et expliquer mentalement ce que représente l'origine.
4. Construire le volume principal.
5. Valider le volume principal si la géométrie est complexe.
6. Ajouter les volumes secondaires.
7. Réaliser les perçages et découpes.
8. Ajouter les répétitions.
9. Ajouter les congés et chanfreins en dernier.
10. Valider le résultat et contrôler son encombrement.
11. Affecter la forme finale à `model`.

En cas d'erreur, reprendre la dernière opération ajoutée : vérifier le plan de travail, la sélection, les dimensions, le sens de l'opération et les intersections.

## 11. Assemblages

Ne pas confondre une pièce unique multi-corps avec un assemblage de composants indépendants.

Pour un assemblage :
- créer chaque composant séparément ;
- conserver des noms explicites ;
- positionner chaque composant à partir d'un repère défini ;
- vérifier les interfaces et les interférences ;
- ne pas fusionner les pièces si l'utilisateur souhaite conserver leur indépendance.

L'export automatique de `model` en STL peut ne pas préserver la structure d'un assemblage comme un format CAO natif. Si l'utilisateur demande plusieurs pièces séparées, vérifier les capacités réelles de l'outil d'export avant de choisir la représentation finale.

## 12. Règle finale

Le résultat doit être compréhensible, paramétrique autant que raisonnable, valide et conforme aux données disponibles. La simplicité et la vérifiabilité priment sur les détails décoratifs inutiles.
