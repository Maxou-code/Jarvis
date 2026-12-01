# Bonnes pratiques de conception mécanique pour Jarvis

## 1. Portée

Cette fiche donne des règles de prudence pour construire des géométries mécaniques. Elle ne constitue pas un calcul de dimensionnement, une certification, ni une validation de sécurité.

Une pièce géométriquement valide peut être trop fragile, impossible à fabriquer ou incompatible avec son assemblage.

## 2. Identifier l'usage

Avant de modéliser, déterminer si la demande concerne :

1. **Concept visuel** : proportions et apparence générales.
2. **Prototype fonctionnel** : interfaces, mouvements, jeux et assemblage.
3. **Pièce destinée à la fabrication** : procédé, matière, tolérances, orientation et contraintes de fabrication.

Si l'usage est inconnu, ne pas présenter des hypothèses comme des exigences.

## 3. Épaisseurs et matière autour des détails

- Éviter les parois très fines par rapport aux dimensions globales.
- Vérifier qu'un trou ne débouche pas trop près d'un bord.
- Préserver suffisamment de matière entre deux perçages.
- Vérifier la matière restante autour des poches et évidements.
- Éviter les pointes, lames ou détails géométriques non nécessaires.
- Ne pas choisir une épaisseur minimale sans connaître le matériau et le procédé.

Il n'existe pas une épaisseur minimale universelle : elle dépend du matériau, du procédé, de l'orientation, de la charge et de la géométrie.

## 4. Perçages et entraxes

Pour chaque perçage, identifier :
- diamètre ;
- position ;
- profondeur ou caractère traversant ;
- distance au bord ;
- entraxe avec les autres trous ;
- fonction éventuelle (passage, fixation, guidage, taraudage).

Ne pas représenter un filetage réel par une simple indication de diamètre si la géométrie du filet est explicitement demandée. Les filetages hélicoïdaux détaillés sont plus coûteux et doivent être modélisés seulement si nécessaires.

## 5. Jeux et ajustements

Pour deux composants qui doivent s'emboîter ou coulisser :
- identifier les surfaces en contact ;
- déterminer si l'ajustement est libre, glissant, serré ou simplement visuel ;
- demander la matière et le procédé si la cote est fonctionnelle ;
- ne pas inventer de tolérance ISO ou de jeu standard ;
- distinguer la cote nominale du jeu réel.

Si les données manquent, proposer une hypothèse explicitement étiquetée et demander validation avant de présenter la pièce comme fonctionnelle.

## 6. Interférences et assemblages

Pour un ensemble de plusieurs composants :
- modéliser les pièces séparément ;
- définir un repère commun ;
- positionner les composants à partir de surfaces ou axes de référence ;
- vérifier les collisions et les recouvrements involontaires ;
- distinguer un contact fonctionnel d'une interférence ;
- conserver les pièces indépendantes si elles doivent être fabriquées séparément.

Un simple assemblage visuel n'est pas une preuve de fonctionnement cinématique.

## 7. Fabrication additive (impression 3D)

Demander ou identifier :
- technologie (FDM, résine, poudre, etc.) ;
- matériau ;
- orientation envisagée ;
- besoin de supports ;
- contraintes de précision et de finition ;
- efforts et température d'utilisation.

Points d'attention :
- parois et détails dépendants du procédé ;
- surplombs et ponts ;
- trous horizontaux et précision des diamètres ;
- retrait, déformation et anisotropie ;
- tolérances d'assemblage ;
- orientation des couches par rapport aux efforts.

Ne pas annoncer une imprimabilité garantie sans connaître l'imprimante, le matériau et les paramètres.

## 8. Usinage

Pour une pièce usinée, examiner :
- accessibilité des outils ;
- rayons internes imposés par les outils ;
- profondeur des poches ;
- épaisseur des parois ;
- surfaces de référence et possibilités de bridage ;
- nombre de mises en position ;
- tolérances et états de surface nécessaires.

Ne pas prétendre qu'une géométrie est usinable sans vérifier l'accès outil et le procédé.

## 9. Sécurité et charges

Si la pièce supporte une personne, retient une charge importante, fonctionne à grande vitesse, contient de la pression, de la chaleur ou participe à un dispositif de sécurité :
- ne pas déclarer la pièce sûre sur la seule base du modèle ;
- demander les conditions d'utilisation et les charges si une étude est demandée ;
- recommander une validation par une personne qualifiée et des essais adaptés ;
- ne pas inventer un matériau ou un coefficient de sécurité.

## 10. Informations à faire apparaître dans la réponse

À la fin d'une modélisation mécanique, résumer brièvement :
- dimensions principales ;
- hypothèses prises ;
- interfaces ou ajustements non spécifiés ;
- validations géométriques réalisées ;
- points restant à vérifier avant fabrication ou utilisation.

Séparer clairement les faits vérifiés des hypothèses.
