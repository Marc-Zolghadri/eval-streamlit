# titre: Réseau de files (Jackson)
# icone: :material/hub:
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from lib import fp
from lib.plots import layout
from lib.ui import header, box, method, fmt, ARDOISE, ORANGE

header("Réseau de files d'attente (Jackson ouvert)",
       "Plusieurs postes reliés par un routage probabiliste, avec reprises possibles : débits de chaque poste, "
       "taux d'occupation, temps de séjour et en-cours du réseau.")

EX_POSTES = pd.DataFrame({"Poste": ["Kitting", "Montage", "Contrôle qualité", "Retouche"],
                          "Arrivées externes γ": [0.4, 0.0, 0.0, 0.0],
                          "Taux de service μ": [0.6, 0.25, 0.6, 0.5],
                          "Serveurs c": [1, 2, 1, 1]})
EX_P = [[0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 0.15], [0, 0, 1, 0]]

c1, c2 = st.columns([1, 3], vertical_alignment="bottom")
n = c1.number_input("Nombre de postes", 1, 12, 4, key="jk_n")
c2.caption("Exemple : flux du lean lab avec 15 % de pièces refusées au contrôle, retouchées puis recontrôlées. "
           "Taux en pièces par minute.")

if n == 4:
    base = EX_POSTES
    baseP = EX_P
else:
    base = pd.DataFrame({"Poste": [f"Poste {i + 1}" for i in range(n)],
                         "Arrivées externes γ": [0.3] + [0.0] * (n - 1),
                         "Taux de service μ": [0.5] * n, "Serveurs c": [1] * n})
    baseP = [[1.0 if j == i + 1 else 0.0 for j in range(n)] for i in range(n)]

left, right = st.columns([1, 1.3], gap="large")
with left:
    st.markdown("**Postes**")
    postes = st.data_editor(base, key=f"jk_p_{n}", hide_index=True, width="stretch", num_rows="fixed",
                            column_config={"Arrivées externes γ": st.column_config.NumberColumn(min_value=0.0, format="%.4f"),
                                           "Taux de service μ": st.column_config.NumberColumn(min_value=0.0001, format="%.4f"),
                                           "Serveurs c": st.column_config.NumberColumn(min_value=1, step=1)})
names = [str(x) for x in postes["Poste"]]
with right:
    st.markdown("**Routage** : probabilité d'aller de la ligne (poste quitté) vers la colonne (poste suivant). "
                "Ce qui manque pour atteindre 1 sort du réseau.")
    Pdf = pd.DataFrame(baseP, columns=[f"→ {x}" for x in names])
    Pdf.insert(0, "De", names)
    Pe = st.data_editor(Pdf, key=f"jk_r_{n}_{'|'.join(names)}", hide_index=True, width="stretch",
                        disabled=["De"], num_rows="fixed",
                        column_config={c: st.column_config.NumberColumn(min_value=0.0, max_value=1.0, format="%.3f")
                                       for c in Pdf.columns[1:]})

P = Pe.iloc[:, 1:].fillna(0).to_numpy(float)
gamma = postes["Arrivées externes γ"].fillna(0).to_numpy(float)
mu = postes["Taux de service μ"].fillna(1).to_numpy(float)
cs = postes["Serveurs c"].fillna(1).astype(int).to_numpy()
if (P.sum(axis=1) > 1 + 1e-9).any():
    bad = [names[i] for i in np.where(P.sum(axis=1) > 1 + 1e-9)[0]]
    st.error(f"Les probabilités qui partent de {', '.join(bad)} dépassent 1.")
    st.stop()
if gamma.sum() <= 0:
    st.error("Il faut au moins un poste avec des arrivées externes γ > 0.")
    st.stop()
try:
    r = fp.jackson(gamma, P, mu, cs)
except np.linalg.LinAlgError:
    st.error("Le routage forme une boucle dont aucune pièce ne sort : ajoutez une sortie.")
    st.stop()

rows = []
for i, s in enumerate(r["stations"]):
    rows.append({"Poste": names[i], "Débit λ": r["lam"][i], "Visites par pièce": r["visites"][i],
                 "Occupation ρ": s["rho"], "Attente W_q": s.get("Wq", np.inf), "Séjour W": s.get("W", np.inf),
                 "En-cours L": s.get("L", np.inf), "Sortie du réseau": r["sortie"][i]})
tab = pd.DataFrame(rows)

m = st.columns(4)
m[0].metric("Débit du réseau", f"{fmt(gamma.sum(), 4)} pièces/min")
if r["stable"]:
    m[1].metric("En-cours total L", fmt(r["L"], 4))
    m[2].metric("Temps de séjour W", f"{fmt(r['W'], 4)} min", help="W = L / Σγ (loi de Little sur tout le réseau)")
ig = int(np.argmax(tab["Occupation ρ"]))
m[3].metric("Poste le plus chargé", names[ig], f"ρ = {tab['Occupation ρ'][ig] * 100:.0f} %", delta_color="off")
st.dataframe(tab.round(4), hide_index=True, width="stretch")

if not r["stable"]:
    sat = [names[i] for i, s in enumerate(r["stations"]) if not s["stable"]]
    box(f"<b>Réseau instable</b> : {', '.join(sat)} reçoit plus de travail qu'il ne peut en traiter (ρ ≥ 1).")
else:
    fig = go.Figure()
    fig.add_bar(x=names, y=[s["Wq"] * v for s, v in zip(r["stations"], r["visites"])], name="Attente", marker_color=ORANGE)
    fig.add_bar(x=names, y=[(s["W"] - s["Wq"]) * v for s, v in zip(r["stations"], r["visites"])], name="Service",
                marker_color=ARDOISE)
    layout(fig, title="Contribution de chaque poste au temps de séjour d'une pièce", ytitle="min", height=360)
    fig.update_layout(barmode="stack")
    st.plotly_chart(fig, width="stretch")
    box(f"Une pièce passe en moyenne <b>{fmt(r['W'], 3)} min</b> dans le réseau. "
        f"Le poste le plus chargé est <b>{names[ig]}</b> ({tab['Occupation ρ'][ig] * 100:.0f} %). "
        "Les reprises augmentent le débit vu par les postes concernés (colonne « Visites par pièce »).")

method("""
**Hypothèses de Jackson** : arrivées externes poissonniennes, services exponentiels, routage markovien
(indépendant du passé), files de capacité illimitée, discipline premier arrivé premier servi.

1. **Équations de trafic** : $\\lambda_j = \\gamma_j + \\sum_i \\lambda_i P_{ij}$, soit $\\lambda = (I - P^T)^{-1}\\gamma$.
2. Chaque poste se comporte comme une file **M/M/c** indépendante de débit $\\lambda_j$ (théorème de Jackson,
   forme produit).
3. $L = \\sum_j L_j$ ; temps de séjour dans le réseau $W = L / \\sum_j \\gamma_j$.

Nombre moyen de visites au poste $j$ par pièce : $v_j = \\lambda_j / \\sum_i \\gamma_i$.
""")
