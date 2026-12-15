# Concepts de base

## À quoi sert la grille GRAI ?

La grille GRAI (Graphes à Résultats et Activités Interreliés, méthode du laboratoire GRAI de Bordeaux) décrit **le système de pilotage** d'une entreprise : qui prend quelles décisions, à quel horizon, et avec quelles informations. Elle complète la description du système physique (les machines, les flux de pièces) par celle du système de décision.

## Les mots à connaître

| Mot | Signification |
|---|---|
| **Fonction** | Colonne de la grille : un domaine de décision (acheter, approvisionner, planifier, gérer les ressources, livrer). |
| **Informations externes / internes** | Colonnes grisées : ce qui vient de l'extérieur (clients, fournisseurs) ou du système physique. |
| **Niveau de décision** | Ligne de la grille, défini par un couple horizon / période. |
| **Horizon H** | Durée sur laquelle une décision engage l'entreprise. |
| **Période P** | Délai au bout duquel la décision est revue. |
| **Centre de décision** | Case où une décision est prise (fonction × niveau). |
| **Cadre de décision** | Lien hiérarchique : un centre fixe les objectifs, variables et contraintes du centre du niveau inférieur. |

## Comment remplir la grille

1. Choisir les fonctions (colonnes) adaptées au système étudié.
2. Fixer les niveaux du plus stratégique (H long) au temps réel.
3. Pour chaque case, se demander : « quelle décision est prise ici ? » et l'écrire en commençant par **DC:**.
4. Noter dans les colonnes d'informations ce qui alimente ces décisions.
5. Tracer ensuite les cadres de décision et les flux d'information sur la grille exportée.

# Pour aller plus loin

## Diagnostic à partir de la grille

On cherche les **incohérences** : un centre sans cadre de décision, deux centres qui décident de la même chose au même niveau, une période plus longue que l'horizon, une décision sans information pour la prendre, une fonction absente d'un niveau.

## Lien avec l'évaluation de performance

Chaque centre de décision fixe des paramètres du système physique : taille des lots, niveau du stock central, cadence de lancement, affectation des opérateurs. Les autres outils du site (loi de Little, VUT, simulation) permettent d'évaluer **l'effet de ces décisions** sur le débit, l'en-cours et le temps de cycle.

Référence : Doumeingts G., *Méthode GRAI : méthode de conception des systèmes en productique*, thèse d'État, Université Bordeaux 1, 1984.
