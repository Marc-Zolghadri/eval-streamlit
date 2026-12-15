# titre: Ligne de production et goulot
# icone: :material/conveyor_belt:
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from lib import fp
from lib.plots import layout
from lib.ui import header, box, method, fmt, ARDOISE, ORANGE, GRIS, BLEU

header("Ligne de production et goulot",
       "Pour une ligne en série : capacité de chaque poste, goulot, taux d'utilisation, puis temps de cycle "
       "et en-cours par l'équation VUT (variabilité × utilisation × temps).")

DEF = pd.DataFrame({
    "Poste": ["Kitting", "Poste 1 – fuselage", "Poste 2 – ailes", "Poste 3 – empennage", "Contrôle qualité"],
    "Machines m": [1, 1, 1, 1, 1],
    "te (min)": [1.5, 2.0, 2.6, 1.8, 1.2],
    "cv temps opératoire": [0.5, 0.75, 1.0, 0.75, 0.5],
})

left, right = st.columns([1.15, 2], gap="large")
with left:
    st.markdown("**Postes de la ligne** (dans l'ordre du flux)")
    df = st.data_editor(DEF, num_rows="dynamic", key="lg_tab", width="stretch", hide_index=True,
                        column_config={"Machines m": st.column_config.NumberColumn(min_value=1, step=1),
                                       "te (min)": st.column_config.NumberColumn(min_value=0.001, format="%.3f"),
                                       "cv temps opératoire": st.column_config.NumberColumn(min_value=0.0, format="%.2f")})
    st.caption("Exemple inspiré d'une ligne du lean lab : remplacez par vos temps chronométrés. "
               "cv = écart-type / moyenne du temps opératoire (pannes et réglages compris).")
    df = df.dropna()
    if df.empty:
        st.stop()
    stations = [dict(nom=str(r[0]), m=int(r[1]), te=float(r[2]), ce2=float(r[3]) ** 2) for r in df.values]
    rb = min(s["m"] / s["te"] for s in stations)
    mode = st.radio("Charge de la ligne", ["Taux d'utilisation du goulot", "Débit d'arrivée λ"], horizontal=True,
                    key="lg_mode")
    if mode.startswith("Taux"):
        u_g = st.slider("Utilisation du goulot", 0.05, 0.99, 0.85, 0.01, format="%.2f", key="lg_u")
        lam = u_g * rb
    else:
        lam = st.number_input("λ (pièces/min)", 0.0001, value=round(0.85 * rb, 4), step=0.01, format="%.4f",
                              key="lg_lam")
    ca = st.number_input("cv des arrivées c_a", 0.0, 3.0, 1.0, 0.05, key="lg_ca",
                         help="1 = arrivées aléatoires (Poisson) ; 0 = arrivées parfaitement régulières.")

res = fp.ligne_serie(stations, lam, ca ** 2)
tab = pd.DataFrame(res["rows"])
with right:
    m = st.columns(4)
    m[0].metric("Goulot", res["goulot"])
    m[1].metric("Débit maxi r_b", f"{fmt(rb * 60, 3)} pièces/h")
    m[2].metric("Temps à vide T₀", f"{fmt(res['T0'], 3)} min")
    m[3].metric("WIP critique W₀", fmt(res["W0"], 3))
    if not res["stable"]:
        box(f"<b>λ = {fmt(lam, 4)} ≥ r_b = {fmt(rb, 4)}</b> : la ligne ne peut pas suivre. "
            "L'en-cours croît sans limite devant le goulot.")
    else:
        m = st.columns(3)
        m[0].metric("Débit TH", f"{fmt(lam * 60, 3)} pièces/h")
        m[1].metric("Temps de cycle CT", f"{fmt(res['CT'], 3)} min", help="Somme des temps de séjour des postes.")
        m[2].metric("En-cours WIP", f"{fmt(res['WIP'], 3)} pièces")
    colors = [ORANGE if i == res["igoulot"] else ARDOISE for i in range(len(tab))]
    t1, t2 = st.tabs(["Utilisation des postes", "Temps de séjour par poste"])
    fig = go.Figure(go.Bar(x=tab["Poste"], y=tab["u"] * 100, marker_color=colors,
                           text=[f"{u * 100:.0f} %" for u in tab["u"]], textposition="outside"))
    fig.add_hline(y=100, line=dict(color=GRIS, dash="dot"))
    layout(fig, ytitle="Utilisation (%)", legend=False, height=360)
    fig.update_yaxes(range=[0, max(110, tab["u"].max() * 115)])
    t1.plotly_chart(fig, width="stretch")
    if res["stable"]:
        fig = go.Figure()
        fig.add_bar(x=tab["Poste"], y=tab["te"], name="Opération t_e", marker_color=ARDOISE)
        fig.add_bar(x=tab["Poste"], y=tab["CTq"], name="Attente CT_q", marker_color=ORANGE)
        layout(fig, ytitle="min", height=360)
        fig.update_layout(barmode="stack")
        t2.plotly_chart(fig, width="stretch")

show = tab.rename(columns={"m": "Machines", "te": "t_e (min)", "ce2": "c_e²", "ca2": "c_a² en entrée",
                           "Capacité": "Capacité (pièces/min)", "u": "Utilisation", "CTq": "Attente (min)",
                           "CT": "Séjour (min)", "WIP": "En-cours"})
st.dataframe(show.round(4), hide_index=True, width="stretch")

if res["stable"]:
    part = tab["CTq"].sum() / res["CT"] * 100
    box(f"Le goulot est <b>{res['goulot']}</b> (utilisation {tab['u'].iloc[res['igoulot']] * 100:.0f} %). "
        f"Les attentes représentent <b>{part:.0f} % du temps de cycle</b>. "
        "Pour réduire CT sans perdre de débit : diminuer la variabilité (c_a, c_e) ou la charge du goulot.")

st.markdown("#### Temps de cycle en fonction de la charge")
us = np.linspace(0.05, 0.97, 60)
cts = [fp.ligne_serie(stations, u * rb, ca ** 2)["CT"] for u in us]
cts_lo = [fp.ligne_serie([dict(s, ce2=s["ce2"] / 4) for s in stations], u * rb, ca ** 2 / 4)["CT"] for u in us]
fig = go.Figure()
fig.add_scatter(x=us * 100, y=cts, name="Variabilité actuelle", line=dict(color=ORANGE, width=3))
fig.add_scatter(x=us * 100, y=cts_lo, name="Variabilité divisée par 2 (cv)", line=dict(color=BLEU, width=2, dash="dash"))
if res["stable"]:
    fig.add_scatter(x=[lam / rb * 100], y=[res["CT"]], mode="markers", name="Point de fonctionnement",
                    marker=dict(size=13, color=ARDOISE))
layout(fig, xtitle="Utilisation du goulot (%)", ytitle="CT (min)", height=380)
fig.update_yaxes(range=[0, min(max(cts), res["T0"] * 15)])
st.plotly_chart(fig, width="stretch")

method("""
- Capacité d'un poste : $m/t_e$ ; goulot = poste de plus faible capacité ; $r_b = \\min_i m_i/t_{e,i}$ ; $T_0 = \\sum_i t_{e,i}$.
- Utilisation : $u_i = \\lambda\\, t_{e,i} / m_i$.
- Attente à un poste (Kingman, généralisée à $m$ machines par Sakasegawa) :
  $CT_q = \\left(\\dfrac{c_a^2 + c_e^2}{2}\\right)\\left(\\dfrac{u^{\\sqrt{2(m+1)}-1}}{m(1-u)}\\right) t_e$.
- Variabilité transmise au poste suivant (lien de flux) :
  $c_d^2 = 1 + (1-u^2)(c_a^2-1) + \\dfrac{u^2}{\\sqrt m}(c_e^2-1)$.
- Temps de cycle de la ligne : $CT = \\sum_i (CT_{q,i} + t_{e,i})$ ; en-cours par la loi de Little : $WIP = \\lambda\\, CT$.

Ce sont des approximations, très bonnes pour une utilisation au-dessus de 50 % environ.
""")
