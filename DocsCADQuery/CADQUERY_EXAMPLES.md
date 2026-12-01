# Exemples CadQuery pour Jarvis

Les exemples sont des motifs de construction. Adapter les dimensions, les repères et les interfaces à la demande. Les scripts supposent que `cq` est déjà disponible et doivent finir par affecter `model`.

## 1. Plaque avec quatre perçages

```python
length = 80
width = 50
thickness = 8
hole_diameter = 5
edge_offset = 10

positions = [
    (-length / 2 + edge_offset, -width / 2 + edge_offset),
    ( length / 2 - edge_offset, -width / 2 + edge_offset),
    (-length / 2 + edge_offset,  width / 2 - edge_offset),
    ( length / 2 - edge_offset,  width / 2 - edge_offset),
]

model = (
    cq.Workplane("XY")
    .box(length, width, thickness)
    .faces(">Z")
    .workplane()
    .pushPoints(positions)
    .hole(hole_diameter)
)
```

## 2. Support en L simple

```python
base_length = 60
base_width = 30
base_thickness = 8
wall_height = 40
wall_thickness = 8

base = cq.Workplane("XY").box(
    base_length, base_width, base_thickness,
    centered=(True, True, False)
)

wall = (
    cq.Workplane("XY")
    .box(
        base_length,
        wall_thickness,
        wall_height,
        centered=(True, True, False)
    )
    .translate((0, base_width / 2 - wall_thickness / 2, base_thickness))
)

model = base.union(wall)
```

Cette géométrie est un concept de support. Les dimensions, les renforts et les fixations doivent être adaptés aux charges et au procédé.

## 3. Boîtier ouvert avec fond et parois

```python
outer_length = 80
outer_width = 60
outer_height = 30
wall = 3
floor = 3

outer = cq.Workplane("XY").box(
    outer_length, outer_width, outer_height,
    centered=(True, True, False)
)

inner = (
    cq.Workplane("XY")
    .box(
        outer_length - 2 * wall,
        outer_width - 2 * wall,
        outer_height - floor,
        centered=(True, True, False)
    )
    .translate((0, 0, floor))
)

model = outer.cut(inner)
```

Vérifier que `wall` et `floor` sont positifs et inférieurs aux dimensions extérieures. Cet exemple crée une cavité ouverte vers le haut.

## 4. Axe à deux diamètres

```python
shaft_radius = 6
shaft_length = 40
shoulder_radius = 10
shoulder_length = 8

main_shaft = cq.Workplane("XY").circle(shaft_radius).extrude(shaft_length)

shoulder = (
    cq.Workplane("XY")
    .workplane(offset=shaft_length)
    .circle(shoulder_radius)
    .extrude(shoulder_length)
)

model = main_shaft.union(shoulder)
```

Cet exemple est géométrique. Les ajustements, congés, rainures, matériau et dimensionnement doivent être spécifiés pour un axe fonctionnel.

## 5. Cylindre avec perçage axial

```python
outer_radius = 15
height = 20
bore_radius = 5

outer = cq.Workplane("XY").circle(outer_radius).extrude(height)
bore_tool = cq.Workplane("XY").circle(bore_radius).extrude(height)

model = outer.cut(bore_tool)
```

Le trou est traversant et coaxial.

## 6. Vérification finale commune

```python
if isinstance(model, cq.Workplane):
    final_shape = model.val()
else:
    final_shape = model

if final_shape is None or not final_shape.isValid():
    raise ValueError("La géométrie finale est invalide")

if final_shape.Volume() <= 0:
    raise ValueError("La géométrie finale n'a pas de volume positif")

bbox = final_shape.BoundingBox()
print("Volume :", final_shape.Volume())
print("Encombrement :", bbox.xlen, bbox.ylen, bbox.zlen)
print("Solides :", len(final_shape.Solids()))
```
