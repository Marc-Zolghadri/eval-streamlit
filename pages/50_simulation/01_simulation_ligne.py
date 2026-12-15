# titre: Simulation d'une ligne
# icone: :material/play_circle:
import math

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from lib import fp
from lib.plots import layout
from lib.ui import header, box, method, fmt, ARDOISE, ORANGE

header("Simulation d'une ligne en série",
       "Simulation à événements discrets d'une ligne de postes à une machine, avec stocks intermédiaires "
       "finis ou illimités : débit, temps de cycle, en-cours, blocages, et comparaison avec le modèle analytique.")

LOIS = ["Exponentielle", "Log-normale", "Gamma", "Normale tronquée", "Constante"]
DEF = pd.DataFrame({
    "Poste": ["Kitting", "Poste 1", "Poste 2", "Poste 3", "Contrôle qualité"],
    "Loi": ["Log-normale"] * 5,
    "te (min)": [1.5, 2.0, 2.6, 1.8, 1.2],
    "cv": [0.5, 0.75, 1.0, 0.75, 0.5],
    "Stock amont": [None, 3, 3, 3, 3],
})

left, right = st.columns([1.2, 2], gap="large")
with left:
    st.markdown("**Postes** (une machine chacun)")
    df = st.data_editor(DEF, num_rows="dynamic", key="sim_tab", width="stretch", hide_index=True,
                        column_config={"Loi": st.column_config.SelectboxColumn(options=LOIS, required=True),
                                       "te (min)": st.column_config.NumberColumn(min_value=0.001, format="%.3f"),
                                       "cv": st.column_config.NumberColumn(min_value=0.0, format="%.2f"),
                                       "Stock amont": st.column_config.NumberColumn(
                                           min_value=0, step=1, help="Places entre le poste précédent et ce poste. "
                                           "Vide = illimité. Ignoré pour le premier poste.")})
    st.caption("Exemple : remplacez par les temps du lean lab. Un stock amont de 0 = pas de place : le poste "
               "précédent reste bloqué tant que ce poste est occupé.")
    mode = st.radio("Entrée de la ligne", ["Matière toujours disponible (ligne saturée)", "Arrivées aléatoires"],
                    key="sim_mode")
    arrivee = dict(mode="saturé")
    if mode.startswith("Arrivées"):
        a1, a2 = st.columns(2)
        ta = a1.number_input("Inter-arrivée moyenne (min)", 0.01, value=3.0, step=0.1, key="sim_ta")
        ca = a2.number_input("cv des arrivées", 0.0, 3.0, 1.0, 0.1, key="sim_ca")
        arrivee = dict(mode="aléatoire", loi="Exponentielle" if ca == 1 else "Log-normale", ta=ta, cv=ca)
    a1, a2 = st.columns(2)
    N = a1.number_input("Pièces simulées", 200, 50000, 5000, 500, key="sim_n")
    seed = a2.number_input("Graine aléatoire", 0, 10 ** 6, 1, key="sim_seed")
    go_ = st.button("Lancer la simulation", type="primary", icon=":material/play_arrow:", width="stretch")

df = df.dropna(subset=["Poste", "te (min)", "cv"])
if df.empty:
    st.stop()
stations = []
for r in df.itertuples(index=False):
    b = r[4]
    stations.append(dict(nom=str(r[0]), loi=str(r[1] or "Exponentielle"), te=float(r[2]), cv=float(r[3]),
                         B=math.inf if b is None or (isinstance(b, float) and math.isnan(b)) else int(b)))

sig = (str(stations), str(arrivee), int(N), int(seed))
if go_ or st.session_state.get("sim_sig") != sig:
    with st.spinner("Simulation en cours…"):
        st.session_state["sim_res"] = fp.simuler_ligne(stations, int(N), arrivee, int(seed))
        st.session_state["sim_sig"] = sig
res = st.session_state["sim_res"]

with right:
    m = st.columns(3)
    m[0].metric("Débit TH", f"{fmt(res['TH'] * 60, 4)} pièces/h")
    m[1].metric("Temps de cycle CT", f"{fmt(res['CT'], 4)} min")
    m[2].metric("En-cours WIP (Little)", fmt(res["WIP"], 4))
    names = [s["nom"] for s in stations]
    t1, t2, t3 = st.tabs(["Occupation des postes", "En-cours dans le temps", "Temps de cycle des pièces"])
    fig = go.Figure()
    fig.add_bar(x=names, y=res["utilisation"] * 100, name="Travail", marker_color=ARDOISE)
    fig.add_bar(x=names, y=res["blocage"] * 100, name="Bloqué (stock aval plein)", marker_color=ORANGE)
    fig.add_bar(x=names, y=np.clip(100 - (res["utilisation"] + res["blocage"]) * 100, 0, None),
                name="En attente de pièce (famine)", marker_color="#D4D5DA")
    layout(fig, ytitle="% du temps", height=360)
    fig.update_layout(barmode="stack")
    t1.plotly_chart(fig, width="stretch")
    t, w = fp.wip_dans_le_temps(res["entree"], res["sortie"])
    fig = go.Figure(go.Scatter(x=t, y=w, line=dict(color=ARDOISE, shape="hv")))
    fig.add_hline(y=res["WIP"], line=dict(color=ORANGE, dash="dash"), annotation_text="moyenne")
    layout(fig, xtitle="Temps (min)", ytitle="Pièces dans la ligne", legend=False, height=360)
    t2.plotly_chart(fig, width="stretch")
    ct = (res["sortie"] - res["entree"])[res["i0"]:]
    fig = go.Figure(go.Histogram(x=ct, nbinsx=50, marker_color=ARDOISE))
    fig.add_vline(x=res["CT"], line=dict(color=ORANGE, width=3), annotation_text="moyenne")
    layout(fig, xtitle="Temps de cycle (min)", ytitle="Pièces", legend=False, height=360)
    t3.plotly_chart(fig, width="stretch")

tab = pd.DataFrame({"Poste": names, "Loi": [s["loi"] for s in stations], "t_e (min)": [s["te"] for s in stations],
                    "cv": [s["cv"] for s in stations],
                    "Stock amont": ["—" if i == 0 else ("illimité" if s["B"] == math.inf else str(s["B"]))
                                    for i, s in enumerate(stations)],
                    "Utilisation": res["utilisation"], "Bloqué": res["blocage"], "Attente moyenne (min)": res["attente"]})
st.dataframe(tab.round(4), hide_index=True, width="stretch")

rb = min(1 / s["te"] for s in stations)
g = names[int(np.argmin([1 / s["te"] for s in stations]))]
txt = (f"Débit simulé <b>{fmt(res['TH'] * 60, 3)} pièces/h</b> pour une capacité du goulot ({g}) de "
       f"<b>{fmt(rb * 60, 3)} pièces/h</b>")
finite = any(s["B"] != math.inf for s in stations[1:])
if arrivee["mode"] == "saturé":
    perte = (1 - res["TH"] / rb) * 100
    txt += f" : <b>{perte:.1f} % de capacité perdue</b>" + (" par les blocages et les famines dus aux stocks limités."
                                                            if finite else ".")
    box(txt)
else:
    lam = 1 / arrivee["ta"]
    if not finite and lam < rb:
        ana = fp.ligne_serie([dict(nom=s["nom"], m=1, te=s["te"], ce2=s["cv"] ** 2) for s in stations], lam,
                             arrivee["cv"] ** 2)
        ecart = (res["CT"] - ana["CT"]) / ana["CT"] * 100
        txt += (f". Modèle analytique (VUT) : CT = <b>{fmt(ana['CT'], 3)} min</b>, simulation : "
                f"<b>{fmt(res['CT'], 3)} min</b> (écart {ecart:+.1f} %).")
    elif lam >= rb:
        txt += ". Les arrivées dépassent la capacité : l'en-cours augmente sans cesse pendant la simulation."
    box(txt, "info")

method("""
**Récurrence sur les dates** (pièce $i$, poste $j$, temps opératoire tiré $S_{j,i}$) :

- début : $d_{j,i} = \\max(D_{j-1,i},\\; D_{j,i-1})$ — la pièce est arrivée et la machine est libre ;
- fin d'opération : $f_{j,i} = d_{j,i} + S_{j,i}$ ;
- départ (blocage après service, stock aval de $B$ places) : $D_{j,i} = \\max(f_{j,i},\\; D_{j+1,\\,i-B-1})$.

Les 10 % premières pièces servent de mise en régime et sont exclues des indicateurs.
TH = pièces sorties / durée ; CT = moyenne (sortie − entrée) ; WIP = TH × CT (loi de Little).
Avec des stocks illimités et des arrivées aléatoires, la simulation se compare à l'équation VUT.
Changer la graine donne une autre réplication : les écarts entre réplications mesurent l'incertitude.
""", "Comment fonctionne la simulation")
