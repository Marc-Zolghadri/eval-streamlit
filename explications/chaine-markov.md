# Concepts de base

## À quoi sert cet outil ?

Une chaîne de Markov décrit un système qui passe d'**état** en **état** de façon aléatoire, la probabilité du prochain état ne dépendant que de l'état actuel. Exemple typique : une machine en marche, en panne ou en réglage.

## Temps discret ou temps continu

- **Temps discret** : on observe le système à intervalles réguliers ; la matrice $P$ donne les probabilités de passage d'un pas au suivant (chaque ligne somme à 1).
- **Temps continu** : les changements arrivent à tout instant ; on donne des **taux** (par exemple 0,02 panne par minute, soit une panne toutes les 50 minutes en moyenne).

## Le régime permanent

Après un certain temps, les probabilités d'être dans chaque état se stabilisent : c'est le vecteur $\pi$. Il donne la part du temps passée dans chaque état, donc la **disponibilité** d'une machine.

## Un exemple simple

Une machine tombe en panne en moyenne toutes les 50 minutes et se répare en 5 minutes. Sa disponibilité vaut $50/(50+5) \approx 91\,\%$. Son temps opératoire effectif est $t_e = t_0 / 0{,}91$.

# Pour aller plus loin

- **Temps de premier passage** : combien de temps, en moyenne, avant d'atteindre un état (première panne, retour en marche).
- **Files d'attente** : une file M/M/1 est une chaîne de Markov en temps continu dont l'état est le nombre de clients.
- **Ligne à deux machines et un stock** : l'état (machine 1, machine 2, niveau du stock) forme une chaîne de Markov, ce qui permet de calculer le débit et l'effet de la taille du stock.
