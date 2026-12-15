# Concepts de base

## À quoi sert cet outil ?

Il évalue un **réseau de postes** : les pièces passent d'un poste à l'autre selon des probabilités, avec parfois des retours (retouches, recontrôles). On obtient le débit vu par chaque poste, son occupation, l'en-cours et le temps de séjour dans le réseau.

## La démarche

1. **Équations de trafic** : le débit qui arrive à un poste est la somme des arrivées externes et de ce qu'envoient les autres postes : $\lambda_j = \gamma_j + \sum_i \lambda_i P_{ij}$.
2. Chaque poste est ensuite traité comme une file **M/M/c** indépendante, avec son débit $\lambda_j$.
3. On additionne les en-cours et on applique la loi de Little au réseau entier.

## Un exemple : les retouches

Si 15 % des pièces sont refusées au contrôle puis retouchées et recontrôlées, le contrôle voit passer $1/0{,}85 \approx 1{,}18$ fois le débit de la ligne. Les reprises consomment de la capacité et allongent le temps de cycle.

# Pour aller plus loin

## Hypothèses du théorème de Jackson

Arrivées externes poissonniennes, services exponentiels, routage indépendant de l'histoire de la pièce, files illimitées. Sous ces hypothèses, la distribution du réseau a une **forme produit** : chaque poste se comporte comme s'il était seul.

## Quand les hypothèses ne tiennent pas

Pour des temps peu variables, des stocks limités ou un en-cours fixé (réseau fermé, CONWIP), on utilise des approximations (méthode de décomposition, analyse de la valeur moyenne) ou la simulation.
