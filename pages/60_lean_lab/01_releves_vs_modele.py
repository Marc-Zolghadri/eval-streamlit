# titre: Relevés du lean lab et modèle
# icone: :material/compare_arrows:
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from lib import fp
from lib.plots import layout
from lib.ui import header, box, method, fmt, ARDOISE, ORANGE, BLEU

header("Relevés du lean lab et modèle",
       "Saisir les mesures faites sur une ligne du lean lab, puis comparer avec ce que prévoient la loi de Little, "
       "le pire cas pratique et l'équation VUT. Les écarts sont la matière de l'analyse.")

DEF = pd.DataFrame({
    "Poste": ["Kitting", "Poste 1", "Poste 2", "Poste 3", "Contrôle qualité"],
    "Machines m": [1, 1, 1, 1, 1],
    "te mesuré (min)": [1.4, 2.1, 2.7, 1.7, 1.1],
    "écart-type (min)": [0.6, 1.4, 2.5, 1.2, 0.5],
    "WIP observé": [1.5, 2.0, 6.0, 1.5, 1.0],
})

c1, c2 = st.columns([1.6, 1], gap="large")
with c1:
    ligne = st.text_input("Ligne observée", "Ligne A", key="ll_nom")
    df = st.data_editor(DEF, num_rows="dynamic", key="ll_tab", width="stretch", hide_index=True,
                        column_config={"Machines m": st.column_config.NumberColumn(min_value=1, step=1),
                                       "te mesuré (min)": st.column_config.NumberColumn(min_value=0.001, format="%.3f"),
                                       "écart-type (min)": st.column_config.NumberColumn(min_value=0.0, format="%.3f"),
                                       "WIP observé": st.column_config.NumberColumn(
                                           min_value=0.0, format="%.2f", help="Pièces au poste (en attente + en cours), "
                                           "moyenne de plusieurs relevés.")})
    st.caption("Valeurs d'exemple : remplacez-les par les relevés de votre groupe "
               "(moyenne et écart-type des temps chronométrés, comptages de pièces).")
with c2:
    th_h = st.number_input("Débit observé (pièces/h)", 0.01, value=20.0, step=1.0, key="ll_th")
    ct_obs = st.number_input("Temps de cycle observé (min)", 0.01, value=40.0, step=1.0, key="ll_ct",
                             help="Moyenne de (sortie − entrée) sur les pièces suivies.")
    ca = st.number_input("cv des lancements c_a", 0.0, 3.0, 0.5, 0.05, key="ll_ca",
                         help="Régularité des lancements en tête de ligne : 0 si on lance à cadence fixe.")

df = df.dropna()
if df.empty:
    st.stop()
stations = [dict(nom=str(r[0]), m=int(r[1]), te=float(r[2]), ce2=(float(r[3]) / float(r[2])) ** 2) for r in df.values]
wip_obs = df["WIP observé"].to_numpy(float)
lam = th_h / 60
res = fp.ligne_serie(stations, lam, ca ** 2)
rb, t0 = res["rb"], res["T0"]
W = wip_obs.sum()

st.markdown(f"#### {ligne} : trois vérifications")
k = st.columns(3)
k[0].metric("Loi de Little : TH × CT", f"{fmt(lam * ct_obs, 3)} pièces", f"WIP compté {fmt(W, 3)}", delta_color="off")
z = fp.zone_ligne(lam, W, rb, t0)
ref = fp.ligne_reference(rb, t0, [W])
k[1].metric("Position / pire cas pratique", {"bonne": "Bonne zone", "mauvaise": "Mauvaise zone",
                                             "impossible": "Au-dessus du meilleur cas"}[z],
            f"TH PWC = {fmt(float(ref['pwc_th'][0]) * 60, 3)} /h", delta_color="off")
if res["stable"]:
    k[2].metric("Temps de cycle prévu (VUT)", f"{fmt(res['CT'], 3)} min",
                f"{(ct_obs - res['CT']) / res['CT'] * 100:+.0f} % observé", delta_color="inverse")
else:
    k[2].metric("Temps de cycle prévu (VUT)", "instable", f"λ ≥ r_b = {fmt(rb * 60, 3)} /h", delta_color="off")

ecart_little = (W - lam * ct_obs) / max(W, 1e-9) * 100
msgs = []
if abs(ecart_little) > 15:
    msgs.append(f"La loi de Little n'est pas vérifiée à {abs(ecart_little):.0f} % près : relevés trop courts, "
                "ligne pas en régime stable, ou pièces mal comptées.")
else:
    msgs.append("La loi de Little est vérifiée (écart de "
                f"{abs(ecart_little):.0f} %) : les relevés sont cohérents entre eux.")
if z == "mauvaise":
    msgs.append("La ligne est <b>sous le pire cas pratique</b> : beaucoup d'en-cours pour le débit obtenu.")
elif z == "impossible":
    msgs.append("Le débit dépasse le meilleur cas : vérifier les temps opératoires (trop longs ?).")
if res["stable"]:
    msgs.append(f"Le goulot calculé est <b>{res['goulot']}</b> (utilisation "
                f"{res['rows'][res['igoulot']]['u'] * 100:.0f} %).")
box("<br>".join(msgs), "info" if z == "bonne" else "")

if res["stable"]:
    tab = pd.DataFrame(res["rows"])
    tab["WIP observé"] = wip_obs
    tab["Écart WIP"] = tab["WIP observé"] - tab["WIP"]
    fig = go.Figure()
    fig.add_bar(x=tab["Poste"], y=tab["WIP"], name="Prévu par le modèle", marker_color=ARDOISE)
    fig.add_bar(x=tab["Poste"], y=tab["WIP observé"], name="Observé", marker_color=ORANGE)
    layout(fig, title="En-cours par poste : modèle et observation", ytitle="pièces", height=360)
    fig.update_layout(barmode="group")
    st.plotly_chart(fig, width="stretch")
    show = tab[["Poste", "m", "te", "ce2", "u", "CT", "WIP", "WIP observé", "Écart WIP"]].rename(
        columns={"m": "Machines", "te": "t_e (min)", "ce2": "c_e²", "u": "Utilisation", "CT": "Séjour prévu (min)",
                 "WIP": "WIP prévu"})
    st.dataframe(show.round(3), hide_index=True, width="stretch")
    j = int(np.argmax(tab["Écart WIP"].abs()))
    st.caption(f"Plus grand écart au poste {tab['Poste'][j]} ({tab['Écart WIP'][j]:+.1f} pièces) : "
               "à expliquer (pannes, manques de pièces, lots, priorités, erreurs de mesure…).")

st.markdown("#### Position de la ligne sur la courbe débit / en-cours")
ws = np.arange(1, max(int(W * 2), int(res["W0"] * 3), 10) + 1, dtype=float)
r2 = fp.ligne_reference(rb, t0, ws)
fig = go.Figure()
fig.add_scatter(x=ws, y=r2["best_th"] * 60, name="Meilleur cas", line=dict(color="#2E8B57", width=3))
fig.add_scatter(x=ws, y=r2["pwc_th"] * 60, name="Pire cas pratique", line=dict(color=ORANGE, width=3, dash="dash"))
fig.add_scatter(x=ws, y=r2["worst_th"] * 60, name="Pire cas", line=dict(color=ARDOISE, dash="dot"))
fig.add_scatter(x=[W], y=[th_h], mode="markers+text", text=[ligne], textposition="top center", name=ligne,
                marker=dict(size=14, color=BLEU))
layout(fig, xtitle="WIP (pièces)", ytitle="TH (pièces/h)", height=380)
st.plotly_chart(fig, width="stretch")

method("""
1. **Little** : le WIP compté doit être proche de TH × CT mesurés. Sinon, les relevés ne sont pas fiables
   ou la ligne n'est pas en régime stable.
2. **Courbes de référence** : avec $r_b$ et $T_0$ calculés à partir des temps mesurés, on place le point
   (WIP, TH) observé ; sous le pire cas pratique, la ligne est dans la « mauvaise » zone.
3. **VUT** : avec λ = débit observé, les cv mesurés ($c_e$ = écart-type / moyenne) et $c_a$, le modèle prévoit
   l'en-cours et le temps de séjour de chaque poste. Les écarts poste par poste orientent l'analyse.
""", "Démarche de comparaison")
