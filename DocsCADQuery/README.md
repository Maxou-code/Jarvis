# Documentation CadQuery pour Jarvis

Ce dossier constitue la documentation de référence de l'outil `create_3d_model`.

## Fichiers

- `CADQUERY_GUIDE.md` : contrat de l'outil, conventions générales et méthode de travail.
- `CADQUERY_OPERATIONS.md` : opérations CadQuery, esquisses, transformations et exemples.
- `CADQUERY_MECHANICAL.md` : bonnes pratiques de conception mécanique et fabrication.
- `CADQUERY_TROUBLESHOOTING.md` : diagnostic des erreurs et stratégie de correction.
- `CADQUERY_EXAMPLES.md` : exemples paramétriques complets.

## Ordre de consultation conseillé

1. Toujours consulter `CADQUERY_GUIDE.md`.
2. Consulter `CADQUERY_OPERATIONS.md` pour choisir les fonctions adaptées.
3. Consulter `CADQUERY_MECHANICAL.md` si la pièce a une fonction mécanique ou doit être fabriquée.
4. Consulter `CADQUERY_TROUBLESHOOTING.md` lorsqu'une génération ou une opération échoue.
5. Utiliser `CADQUERY_EXAMPLES.md` comme bibliothèque de motifs de construction, pas comme modèles à recopier aveuglément.

## Règle de priorité

Le contrat réel de `create_3d_model` et les capacités de la version de CadQuery installée priment sur cette documentation. Ne jamais supposer qu'une fonction ou une option existe dans la version installée : en cas de doute, utiliser une méthode connue ou signaler l'incertitude.

La documentation ne remplace ni une vérification d'ingénierie, ni une validation dimensionnelle, ni un essai physique.
