# Concepts de base

## À quoi sert cet outil ?

Pour une ligne de postes en série, l'outil calcule la **capacité** de chaque poste, identifie le **goulot**, puis prévoit le **temps de cycle** et l'**en-cours** pour un débit donné.

## Les mots à connaître

| Mot | Signification |
|---|---|
| **$t_e$** | Temps opératoire effectif moyen (pannes, réglages et petites pertes compris). |
| **$c_e$** | Coefficient de variation du temps opératoire : écart-type / moyenne. |
| **$c_a$** | Coefficient de variation des intervalles entre arrivées. |
| **Capacité** | $m / t_e$ : nombre de pièces que le poste peut traiter par unité de temps. |
| **Goulot** | Poste de plus faible capacité ; il fixe le débit maximal $r_b$. |
| **Utilisation $u$** | Part du temps où le poste travaille : $u = \lambda t_e / m$. |

## L'équation VUT

Le temps d'attente devant un poste s'écrit comme un produit de trois termes :

$$CT_q = V \times U \times T = \frac{c_a^2 + c_e^2}{2} \times \frac{u}{1-u} \times t_e \quad (m = 1)$$

- **V**ariabilité : plus les arrivées et les temps sont irréguliers, plus on attend ;
- **U**tilisation : l'attente explose quand $u$ s'approche de 1 ;
- **T**emps : l'attente est proportionnelle au temps opératoire.

# Pour aller plus loin

## Propagation de la variabilité

Un poste très chargé et très variable transmet sa variabilité au poste suivant. Le coefficient des départs vaut $c_d^2 = 1 + (1-u^2)(c_a^2-1) + \dfrac{u^2}{\sqrt m}(c_e^2-1)$. C'est pourquoi réduire la variabilité **en amont** du goulot est souvent payant.

## Pistes d'amélioration à tester avec l'outil

1. Réduire $c_e$ au goulot (standardisation, maintenance préventive, SMED).
2. Lancer à cadence régulière ($c_a$ faible).
3. Ajouter une machine ou un opérateur au goulot ($m$), ou rééquilibrer les postes.
4. Accepter une utilisation un peu plus faible pour gagner beaucoup en temps de cycle.

## Limites

Approximations de Kingman et Sakasegawa : bonnes pour $u > 0{,}5$ environ, stocks illimités, pas de lots. La page *Simulation* permet de vérifier les cas où ces hypothèses ne tiennent pas.
