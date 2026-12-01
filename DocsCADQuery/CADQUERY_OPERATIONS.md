# Référence des opérations CadQuery pour Jarvis

Cette fiche aide Jarvis à choisir une méthode de construction. Elle ne remplace pas la documentation de l'API de la version installée. Les signatures et options peuvent varier : en cas de doute, rester sur les opérations déjà maîtrisées.

## 1. Primitives

| Opération | Rôle | Exemple indicatif |
|---|---|---|
| `box(x, y, z)` | Pavé droit | `cq.Workplane("XY").box(40, 30, 8)` |
| `circle(r)` | Cercle d'esquisse | `cq.Workplane("XY").circle(5)` |
| `rect(x, y)` | Rectangle d'esquisse | `cq.Workplane("XY").rect(40, 20)` |
| `cylinder(h, r)` | Cylindre | `cq.Workplane("XY").cylinder(20, 5)` |
| `sphere(r)` | Sphère | `cq.Workplane("XY").sphere(10)` |
| `cone(h, r1, r2)` | Cône / tronc de cône | vérifier la signature de la version |
| `polygon(n, diameter)` | Polygone régulier | vérifier si le diamètre est circonscrit ou inscrit |

Les primitives de volume sont utiles pour les formes simples. Les esquisses extrudées sont souvent préférables lorsque le profil doit être modifié.

## 2. Esquisse et extrusion

Motif classique :

```python
profile = cq.Workplane("XY").rect(40, 20)
solid = profile.extrude(8)
model = solid
```

Pour une extrusion dans l'autre sens, vérifier le signe de la hauteur et l'orientation du plan.

## 3. Révolution (`revolve`)

Utilisation : pièces de révolution telles que bagues, poulies, moyeux, boutons, axes épaulés et corps tournés.

Principe :
1. Dessiner une section 2D.
2. Définir l'axe de révolution.
3. Faire tourner le profil autour de cet axe.

Exemple conceptuel à adapter et vérifier dans la version installée :

```python
profile = (
    cq.Workplane("XZ")
    .moveTo(10, 0)
    .lineTo(20, 0)
    .lineTo(20, 10)
    .lineTo(12, 10)
    .lineTo(12, 30)
    .lineTo(10, 30)
    .close()
)

model = profile.revolve(360, (0, 0), (0, 1))
```

L'axe et les coordonnées dépendent du plan d'esquisse. Vérifier l'orientation avant de considérer cet exemple comme adapté à une pièce réelle.

## 4. Balayage (`sweep`)

Utilisation : tuyaux, conduits, poignées et profils suivant une trajectoire.

Principe :
- créer une trajectoire ;
- créer une section fermée ;
- balayer la section le long de la trajectoire.

Le balayage peut échouer si la trajectoire se replie, si la section s'auto-intersecte ou si le profil est mal orienté. Garder une trajectoire simple et tester d'abord une section circulaire.

## 5. Lissage entre sections (`loft`)

Utilisation : transitions entre plusieurs profils, par exemple carré vers cercle ou conduit de section variable.

Principe :
- créer plusieurs sections sur des plans distincts ;
- s'assurer que les sections sont ordonnées et compatibles ;
- utiliser `loft()` pour construire la transition.

Éviter les sections qui se croisent ou changent brutalement de topologie. Vérifier l'orientation et l'emplacement de chaque profil.

## 6. Coque (`shell`)

Utilisation : enveloppes creuses, boîtiers et pièces à parois.

Une opération de coque dépend fortement des faces retirées et de l'épaisseur demandée. Les géométries concaves, les petits rayons et les épaisseurs trop grandes peuvent provoquer un échec.

Ne pas utiliser `shell` comme raccourci automatique pour chaque boîtier. Une méthode par volume extérieur moins volume intérieur peut être plus simple et plus robuste pour une enveloppe prismatique.

## 7. Opérations booléennes

```python
combined = solid_a.union(solid_b)
cut_result = solid_a.cut(tool_solid)
common = solid_a.intersect(solid_b)
```

Bonnes pratiques :
- les volumes à fusionner doivent réellement se rencontrer ;
- éviter les tangences exactes ;
- vérifier les résultats après chaque booléen complexe ;
- construire l'outil de coupe avec une pénétration suffisante ;
- éviter les faces coplanaires ambiguës.

## 8. Transformations

Les transformations permettent de positionner une géométrie.

Exemples indicatifs :

```python
moved = solid.translate((10, 0, 5))
rotated = solid.rotate((0, 0, 0), (0, 0, 1), 90)
```

Toujours documenter :
- le repère utilisé ;
- le point ou l'axe de rotation ;
- l'angle ;
- l'ordre des transformations.

L'ordre translation/rotation peut changer le résultat. Ne pas supposer que les transformations sont interchangeables.

## 9. Symétrie et répétitions

Motifs utiles :
- `mirror()` pour une symétrie ;
- `rarray()` pour une grille rectangulaire de positions ;
- `polarArray()` pour une répétition circulaire ;
- `pushPoints()` pour fournir des positions calculées.

Exemple de perçages :

```python
positions = [(-20, -10), (20, -10), (-20, 10), (20, 10)]

model = (
    cq.Workplane("XY")
    .box(60, 40, 8)
    .faces(">Z")
    .workplane()
    .pushPoints(positions)
    .hole(4)
)
```

Vérifier le nombre de répétitions, l'espacement, le centre du motif et l'orientation du plan de travail.

## 10. Finitions

- `fillet(r)` : arrondi.
- `chamfer(d)` : chanfrein.
- `hole(d, depth=...)` : perçage depuis un plan de travail.
- `cutBlind(-depth)` : poche à profondeur définie.

Appliquer les finitions après les opérations structurelles. Les arêtes doivent être sélectionnées précisément.

## 11. Choisir la bonne stratégie

| Forme recherchée | Stratégie généralement adaptée |
|---|---|
| Plaque, support, équerre | Esquisse + extrusion |
| Cylindre, bague, poulie | Primitive cylindrique ou révolution |
| Axe épaulé | Révolution ou cylindres fusionnés |
| Boîtier prismatique | Volume extérieur - volume intérieur |
| Tuyau courbe | Sweep |
| Transition de sections | Loft |
| Motif de trous | `pushPoints`, `rarray` ou `polarArray` |
| Pièce symétrique | Construire une moitié puis miroir, si cela simplifie réellement |
| Forme organique simple | Loft ou sweep, selon la géométrie |

Ne pas choisir une opération avancée uniquement parce qu'elle existe. La méthode la plus simple et robuste est préférable.
