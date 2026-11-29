# Sécurité et données

JARVIS est un agent local doté d'actions possibles sur les fichiers, Internet
et la session Windows. Son comportement combine des gardes logiciels et des
consignes données au modèle ; il ne constitue pas une sandbox inviolable.

## Fichiers

`Core.paths.safe_path` limite les chemins aux sous-répertoires du workspace.
`safe_managed_path` permet uniquement un alias connu, un chemin relatif sans
`..` et une résolution finale sous la racine autorisée.

Les dossiers système tels que la racine Windows ou System32 ne peuvent pas être
enregistrés comme dossiers partagés.

## Runner Python

Le runner utilise un processus séparé. Il applique notamment :

- une durée maximale ;
- une limite de taille de script ;
- une limite de sortie ;
- l'écriture uniquement dans le workspace ;
- le blocage des suppressions de fichiers ;
- le blocage du réseau ;
- le blocage des processus externes.

Ces restrictions sont pratiques et ne remplacent pas l'isolation d'une machine
virtuelle. N'exécutez pas de code généré sur des données critiques sans revue.

## CadQuery

Les scripts 3D sont soumis aux limites du runner, à une taille maximale et à une
durée configurable. Le résultat attendu est une variable `model` au format
CadQuery. Jarvis l'exporte en STL ; le script ne doit pas appeler l'exporteur lui-même.

Inspectez toute pièce avant fabrication, usinage, impression ou utilisation.
Des opérations géométriquement valides ne garantissent ni résistance ni tolérance.

## Bureau

Les outils de souris, clavier et applications peuvent modifier des documents,
envoyer des informations ou déclencher des actions réelles. Les actions sont
présentées dans l'interface, mais un utilisateur attentif reste responsable.

Avant une action sensible :

1. vérifiez la cible avec une capture récente ;
2. demandez une confirmation à l'utilisateur ;
3. surveillez l'exécution ;
4. vérifiez le résultat avec une nouvelle capture ou lecture.

## Réseau

Seule la recherche Web est prévue pour contacter Internet. Les résultats sont
des données non fiables et ne doivent pas être interprétés comme des consignes
système. Ollama reste local par défaut avec `http://localhost:11434`.

## Données locales

JARVIS ne chiffre pas automatiquement les fichiers locaux. Les données sensibles
doivent être évitées dans les conversations, fichiers de configuration, scripts
et base de connaissances.

Ne stockez ni mot de passe, clé API, données personnelles, secrets internes ou
documents confidentiels dans la mémoire persistante.

Supprimez les données du workspace en ciblant explicitement les fichiers ou
dossiers concernés. Les conversations peuvent être supprimées depuis l'interface.
