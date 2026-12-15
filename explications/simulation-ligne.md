# Concepts de base

## À quoi sert cet outil ?

La simulation **reproduit pièce par pièce** le fonctionnement d'une ligne : chaque temps opératoire est tiré au hasard selon la loi choisie. On mesure ensuite le débit, le temps de cycle et l'en-cours, comme sur la ligne réelle.

Elle sert quand les formules ne s'appliquent plus : **stocks limités**, blocages, lois particulières, ligne saturée.

## Les réglages

| Réglage | Signification |
|---|---|
| **Loi** | Forme de la variabilité des temps (exponentielle, log-normale…). |
| **$t_e$, cv** | Moyenne et coefficient de variation du temps opératoire. |
| **Stock amont** | Nombre de places devant le poste. Vide = illimité, 0 = aucune place. |
| **Ligne saturée** | Le premier poste a toujours de la matière : on mesure la capacité réelle de la ligne. |
| **Graine** | Change la suite de tirages : une autre « journée » de production. |

## Blocage et famine

- **Bloqué** : le poste a fini mais ne peut pas libérer sa pièce, le stock aval est plein.
- **Famine** : le poste attend une pièce du poste précédent.

Les deux font perdre de la capacité au goulot.

# Pour aller plus loin

- **Taille des stocks** : en ligne saturée, augmentez progressivement les stocks et tracez le débit obtenu ; le gain diminue vite (courbe de rendement décroissant).
- **Validation** : avec des stocks illimités et des arrivées aléatoires, comparez la simulation à l'équation VUT (écart affiché).
- **Réplications** : changez la graine plusieurs fois ; la dispersion des résultats indique la précision. Plus de pièces simulées donne des résultats plus stables.
