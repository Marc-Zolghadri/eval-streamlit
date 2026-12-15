# Factory Physics · EVAL — ISAE-Supméca

Plateforme pédagogique en Python / [Streamlit](https://streamlit.io) du module **EVAL** (évaluation de performance
des systèmes de production et des chaînes logistiques, 2ᵉ année) : outils de modélisation utilisables
en séance, sans logiciel à installer, illustrés par le **lean lab** de l'école.

## Contenu

| Section | Pages |
|---|---|
| Pilotage · GRAI | Grille GRAI configurable (nombre et noms des colonnes et des lignes, saisie des cellules, centres de décision, export CSV/JSON) |
| Factory Physics | Loi de Little ; meilleur cas, pire cas, pire cas pratique ; ligne en série, goulot, équation VUT |
| Files d'attente | M/M/1, M/M/c, M/M/1/K, G/G/c (Kingman) ; réseau de Jackson ouvert avec reprises |
| Chaînes de Markov | Temps discret et continu, régime permanent, évolution, disponibilité, temps de premier passage |
| Simulation | Ligne en série à stocks finis ou illimités (blocage, famine), comparaison avec la VUT |
| Lean lab | Relevés d'une ligne comparés à Little, au pire cas pratique et à la VUT |

Chaque page a trois onglets : **Outil**, **Concepts de base**, **Pour aller plus loin**
(textes dans `explications/<adresse-de-la-page>.md`, modifiables sans toucher au code).

## Ajouter une page

Même principe que le site Six Sigma : déposer un fichier `.py` dans `pages/NN_section/`, avec en tête

```python
# titre: Nom affiché dans le menu
# icone: :material/nom_icone:
```

Pour une nouvelle section, créer `pages/NN_nom/_section.txt` (première ligne = nom de la section).

## Lancer en local

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Déploiement

[Streamlit Community Cloud](https://share.streamlit.io) : dépôt `eval-streamlit`, branche `main`, fichier principal `app.py`.
Chaque modification poussée sur `main` est publiée automatiquement.

## Organisation du code

- `app.py` — navigation (découverte automatique des pages)
- `lib/ui.py` — thème et encadrés ; couleurs ISAE-Supméca (#474C5A, #FF6E39)
- `lib/fp.py` — tous les calculs (Little, VUT, files, Jackson, Markov, simulation), sans interface
- `lib/plots.py`, `lib/export.py`, `lib/explications.py` — graphiques, téléchargement des résultats, onglets d'explication

Usage pédagogique : les modèles sont des approximations en régime stable ; vérifier leurs hypothèses avant de conclure.

## Licence

© 2026 Marc Zolghadri · ISAE-Supméca. Voir le fichier [LICENSE](LICENSE).

- **Code source** (Python, mise en page, organisation du site) : tous droits réservés. Aucune réutilisation sans autorisation écrite.
- **Contenus pédagogiques** créés par l'auteur (textes explicatifs, exemples, grille GRAI du cours, données d'exemple du lean lab) : [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/deed.fr).
- **Éléments de tiers** (logo ISAE-Supméca, méthodes et résultats publiés cités, bibliothèques logicielles) : soumis aux droits de leurs titulaires.
