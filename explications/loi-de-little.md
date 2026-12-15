# Concepts de base

## À quoi sert cet outil ?

La **loi de Little** relie trois grandeurs moyennes d'un système en régime stable :

$$WIP = TH \times CT$$

- **WIP** (*work in process*) : nombre moyen de pièces dans le système ;
- **TH** (*throughput*) : débit moyen, en pièces par unité de temps ;
- **CT** (*cycle time*) : temps moyen passé par une pièce dans le système.

Elle s'applique à une machine, à une ligne, à un atelier ou à un stock, quelles que soient les lois des temps.

## Un exemple simple

Une ligne contient en moyenne 12 avions en cours et en sort 30 par heure (0,5 par minute). Chaque avion y passe en moyenne 12 / 0,5 = **24 minutes**.

## Les trois courbes de référence

Avec seulement deux paramètres de la ligne :

- $r_b$ : débit du goulot (capacité du poste le plus lent) ;
- $T_0$ : temps de traversée à vide (somme des temps opératoires) ;

on trace le **meilleur cas** (aucune variabilité), le **pire cas** (les pièces avancent en un seul lot) et le **pire cas pratique** (ligne équilibrée avec des temps très variables). Le WIP critique $W_0 = r_b T_0$ est l'en-cours minimal pour atteindre le débit maximal dans le meilleur cas.

# Pour aller plus loin

## Lire la position d'une ligne

- Au-dessus du pire cas pratique : « bonne » zone, la ligne fait mieux qu'une ligne très variable.
- En dessous : « mauvaise » zone, il y a des gains importants à chercher (pannes, lots, déséquilibre).
- Au-dessus du meilleur cas : impossible, un paramètre ou une mesure est faux.

## Conséquences pratiques

Augmenter le WIP au-delà de $W_0$ n'augmente presque plus le débit mais allonge le temps de cycle. C'est la justification des systèmes à en-cours limité (CONWIP, kanban) étudiés en lean.

## Conditions d'application

Little exige un système stable (le WIP ne dérive pas) et des moyennes sur une période suffisamment longue. Sur un relevé de quelques minutes dans le lean lab, l'égalité n'est qu'approchée.

Référence : Little J. D. C., « A proof for the queuing formula L = λW », *Operations Research*, 1961 ; Hopp & Spearman, *Factory Physics*, chap. 7.
