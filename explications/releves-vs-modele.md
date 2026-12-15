# Concepts de base

## À quoi sert cet outil ?

Il confronte les **mesures faites sur une ligne du lean lab** aux prévisions des modèles. Trois vérifications sont faites :

1. **Loi de Little** : le WIP compté est-il égal à TH × CT mesurés ? Sinon, les relevés ou le régime sont en cause.
2. **Courbes de référence** : la ligne est-elle au-dessus ou en dessous du pire cas pratique ?
3. **Équation VUT** : l'en-cours et le temps de cycle prévus poste par poste correspondent-ils à l'observation ?

## Que mesurer dans le lean lab ?

- Pour chaque poste : une dizaine de temps opératoires (moyenne et écart-type), et le nombre de pièces présentes à plusieurs instants.
- Pour la ligne : le nombre d'avions sortis sur la durée de l'essai (débit), et les dates d'entrée et de sortie de quelques avions suivis (temps de cycle).

# Pour aller plus loin

## Interpréter les écarts

Un écart entre modèle et observation n'est pas un échec : il montre ce que le modèle ne prend pas en compte. Causes fréquentes : manque de pièces au kitting, attente du chariot, lots, priorités entre lignes, opérateurs partagés, régime transitoire en début d'essai.

## Proposer une amélioration

Modifier un paramètre dans le modèle (cv du goulot, cadence de lancement, nombre d'opérateurs), estimer le gain, le tester lors d'un nouvel essai au lean lab, puis comparer à nouveau.
