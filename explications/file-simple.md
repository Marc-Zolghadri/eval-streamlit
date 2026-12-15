# Concepts de base

## À quoi sert cet outil ?

Il évalue un **poste unique** où des clients (pièces, ordres, chariots) arrivent, attendent puis sont servis. On obtient le taux d'occupation, l'attente moyenne, le temps de séjour et le nombre moyen de clients.

## Notation de Kendall

**A / S / c / K** : loi des arrivées / loi des services / nombre de serveurs / capacité du système.
M désigne une loi exponentielle (sans mémoire), G une loi quelconque.

## Les grandeurs calculées

| Symbole | Signification |
|---|---|
| $\lambda$ | Taux d'arrivée (clients par unité de temps) |
| $\mu$ | Taux de service d'un serveur ($1/\mu$ = durée moyenne de service) |
| $\rho$ | Taux d'occupation : $\lambda / (c\mu)$, doit être < 1 |
| $W_q$, $W$ | Attente moyenne, temps de séjour moyen |
| $L_q$, $L$ | Nombre moyen de clients en attente, dans le système |

## Un exemple simple

Un poste de contrôle reçoit 0,8 pièce par minute et contrôle en moyenne 1 pièce par minute (M/M/1). Il est occupé 80 % du temps ; une pièce y passe en moyenne $1/(1 - 0{,}8) = 5$ minutes, dont 4 à attendre.

# Pour aller plus loin

- **Effet de la charge** : en M/M/1, passer de 80 % à 90 % d'occupation double le temps de séjour (5 → 10 min).
- **Mutualiser** : deux serveurs partageant une file (M/M/2) font beaucoup mieux que deux postes séparés de même capacité.
- **Capacité limitée** (M/M/1/K) : la file ne déborde jamais, mais une partie des clients est perdue ou bloquée en amont.
- **Variabilité** (G/G/c) : à charge égale, des services réguliers ($c_e$ petit) réduisent fortement l'attente.
