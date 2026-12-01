# Dépannage CadQuery pour Jarvis

## 1. Règle générale

Lorsqu'un script échoue, identifier la dernière opération ajoutée et isoler le problème. Ne pas réécrire toute la pièce sans raison et ne jamais remplacer silencieusement une géométrie défaillante par une forme de secours.

## 2. Procédure de diagnostic

1. Lire le message d'erreur complet.
2. Identifier l'opération et la ligne concernées.
3. Vérifier les dimensions et les unités.
4. Vérifier le plan de travail et son orientation.
5. Vérifier la sélection de faces ou d'arêtes.
6. Vérifier que les volumes se croisent comme prévu.
7. Tester l'étape immédiatement précédente.
8. Réintroduire l'opération fautive avec une géométrie simplifiée.
9. Valider le solide après correction.

## 3. Erreurs fréquentes

### Trou ou poche dans la mauvaise direction

Causes possibles :
- plan de travail orienté différemment de ce qui était supposé ;
- face sélectionnée inattendue ;
- profondeur ou signe incorrect.

Correction :
- vérifier la face sélectionnée ;
- contrôler le repère local ;
- tester sur une géométrie simple ;
- vérifier que l'outil de coupe pénètre réellement la matière.

### Sélection de plusieurs faces ou arêtes

Causes possibles :
- sélecteur directionnel trop général ;
- plusieurs faces coplanaires ;
- géométrie modifiée par un booléen.

Correction :
- rendre la sélection plus précise ;
- séparer les opérations ;
- vérifier le nombre d'éléments sélectionnés lorsque l'API le permet ;
- éviter de dépendre d'un ordre de sélection non garanti.

### Échec d'une union

Causes possibles :
- volumes disjoints ;
- contact uniquement par une arête ou un point ;
- faces coplanaires ou tangentes ;
- géométrie invalide en entrée.

Correction :
- vérifier l'intersection réelle ;
- créer un chevauchement positif cohérent avec l'intention ;
- valider chaque volume séparément ;
- simplifier les détails proches de la jonction.

### Échec d'une coupe

Causes possibles :
- outil de coupe qui ne rencontre pas le solide ;
- outil tangent ou coplanaire ;
- mauvais sens de coupe ;
- profondeur insuffisante.

Correction :
- vérifier la position de l'outil ;
- augmenter la profondeur uniquement si la conception le justifie ;
- prolonger légèrement l'outil au-delà des faces à traverser lorsqu'une coupe traversante est voulue ;
- éviter les contacts exactement coplanaires.

### Échec de fillet ou chamfer

Causes possibles :
- rayon ou distance trop grand ;
- arêtes trop proches ;
- paroi trop mince ;
- sélection d'arêtes incorrecte ;
- topologie complexe.

Correction :
- réduire le rayon ;
- sélectionner moins d'arêtes ;
- appliquer les finitions plus tôt ou plus tard selon la topologie ;
- retirer temporairement la finition pour vérifier le corps principal.

### Volume nul ou forme invalide

Causes possibles :
- esquisse ouverte ou auto-intersectée ;
- dimensions nulles ou négatives ;
- booléen raté ;
- extrusion de longueur nulle ;
- résultat composé uniquement de faces ou d'arêtes.

Correction :
- contrôler l'esquisse ;
- contrôler les paramètres ;
- tester chaque opération séparément ;
- ne pas masquer l'erreur par une forme de remplacement.

## 4. Validation incrémentale

Pour une pièce complexe, valider après les étapes importantes :

```python
base = cq.Workplane("XY").box(60, 40, 10)

base_shape = base.val()
if not base_shape.isValid() or base_shape.Volume() <= 0:
    raise ValueError("Le volume de base est invalide")

# Ajouter ici une seule opération à la fois.
body = base.faces(">Z").workplane().hole(5)

body_shape = body.val()
if not body_shape.isValid() or body_shape.Volume() <= 0:
    raise ValueError("L'opération de perçage a produit une forme invalide")

model = body
```

Ne pas multiplier les validations coûteuses après chaque micro-opération sur une géométrie très lourde. Les placer aux frontières logiques.

## 5. Contrôles de cohérence

Comparer les dimensions de la boîte englobante aux dimensions attendues.

```python
shape = model.val() if isinstance(model, cq.Workplane) else model
bbox = shape.BoundingBox()

if min(bbox.xlen, bbox.ylen, bbox.zlen) <= 0:
    raise ValueError("Une dimension de l'encombrement est nulle")

print("X:", bbox.xlen)
print("Y:", bbox.ylen)
print("Z:", bbox.zlen)
print("Volume:", shape.Volume())
```

Un contrôle automatique ne connaît pas nécessairement les dimensions attendues. Comparer les résultats aux paramètres de conception.

## 6. Gestion des hypothèses

Si une opération ne peut être réalisée qu'en choisissant une cote non fournie :
- demander la cote si elle est fonctionnelle ;
- sinon choisir une valeur de conception raisonnable uniquement pour un concept ;
- annoncer explicitement cette hypothèse ;
- ne pas transformer une hypothèse en fait.

## 7. Ne pas faire

- Ne pas supprimer un trou ou un détail demandé pour faire passer le script.
- Ne pas remplacer une pièce par un cube de secours.
- Ne pas ignorer une exception et exporter un ancien résultat.
- Ne pas réduire toutes les dimensions au hasard.
- Ne pas déclarer une pièce valide sans vérifier la géométrie finale.
- Ne pas affirmer qu'une pièce est fabricable ou sûre sur la seule base de `isValid()`.
