# titre: Loi de Little et courbes de référence
# icone: :material/functions:
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from lib import fp
from lib.plots import layout
from lib.ui import header, box, method, fmt, ARDOISE, ORANGE, BLEU, GRIS, VERT

header("Loi de Little et courbes de référence",
       "WIP = TH × CT : relier en-cours, débit et temps de cycle, puis situer une ligne entre le meilleur cas, "
       "le pire cas et le pire cas pratique.")

st.markdown("#### 1. Calculateur de la loi de Little")
c1, c2, c3, c4 = st.columns(4)
inc = c1.radio("Inconnue", ["Temps de cycle CT", "En-cours WIP", "Débit TH"], key="li_inc")
unite = c1.text_input("Unité de temps", "min", key="li_u")
wip = th = ct = None
if inc != "En-cours WIP":
    wip = c2.number_input("En-cours WIP (pièces)", 0.0, value=12.0, step=1.0, key="li_wip")
if inc != "Débit TH":
    th = c3.number_input(f"Débit TH (pièces / {unite})", 0.0001, value=0.5, step=0.05, format="%.4f", key="li_th")
if inc != "Temps de cycle CT":
    ct = c4.number_input(f"Temps de cycle CT ({unite})", 0.0001, value=24.0, step=1.0, key="li_ct")
W, T, C = fp.little(wip, th, ct)
m1, m2, m3 = st.columns(3)
m1.metric("En-cours WIP", f"{fmt(W, 3)} pièces")
m2.metric("Débit TH", f"{fmt(T, 4)} pièces/{unite}", help=f"soit {fmt(T * 60, 3)} pièces par 60 {unite}")
m3.metric("Temps de cycle CT", f"{fmt(C, 3)} {unite}")
box(f"Avec <b>{fmt(W, 3)} pièces</b> en cours et un débit de <b>{fmt(T, 4)} pièces/{unite}</b>, "
    f"une pièce reste en moyenne <b>{fmt(C, 3)} {unite}</b> dans le système.")

st.divider()
st.markdown("#### 2. Meilleur cas, pire cas, pire cas pratique")
left, right = st.columns([1, 2], gap="large")
with left:
    rb = st.number_input(f"Débit du goulot r_b (pièces/{unite})", 0.001, value=0.5, step=0.05, format="%.4f",
                         key="li_rb", help="Capacité du poste le plus lent : m / t_e.")
    t0 = st.number_input(f"Temps de traversée à vide T₀ ({unite})", 0.001, value=8.0, step=0.5, key="li_t0",
                         help="Somme des temps opératoires de tous les postes, sans aucune attente.")
    wmax = st.slider("WIP maximal tracé", 2, 100, 30, key="li_wmax")
    st.markdown("**Points observés** (facultatif) : WIP mesuré et débit mesuré.")
    obs = st.data_editor(pd.DataFrame({"WIP": [3.0, 6.0, 12.0], "TH": [0.30, 0.38, 0.45]}), num_rows="dynamic",
                         key="li_obs", width="stretch", hide_index=True)
    st.caption("Points d'exemple : remplacez-les par vos relevés.")
w = np.arange(1, wmax + 1, dtype=float)
ref = fp.ligne_reference(rb, t0, w)
W0 = ref["W0"]
with right:
    m1, m2, m3 = st.columns(3)
    m1.metric("WIP critique W₀ = r_b·T₀", fmt(W0, 3))
    m2.metric("Débit maxi r_b", f"{fmt(rb, 4)} /{unite}")
    m3.metric("T₀", f"{fmt(t0, 3)} {unite}")
    tab1, tab2 = st.tabs(["Débit en fonction du WIP", "Temps de cycle en fonction du WIP"])
    for tab, key, ytitle in ((tab1, "th", f"TH (pièces/{unite})"), (tab2, "ct", f"CT ({unite})")):
        fig = go.Figure()
        fig.add_scatter(x=w, y=ref[f"best_{key}"], name="Meilleur cas", line=dict(color=VERT, width=3))
        fig.add_scatter(x=w, y=ref[f"pwc_{key}"], name="Pire cas pratique (PWC)", line=dict(color=ORANGE, width=3, dash="dash"))
        fig.add_scatter(x=w, y=ref[f"worst_{key}"], name="Pire cas", line=dict(color=ARDOISE, width=2, dash="dot"))
        o = obs.dropna()
        if len(o):
            y = o["TH"] if key == "th" else o["WIP"] / o["TH"].replace(0, np.nan)
            fig.add_scatter(x=o["WIP"], y=y, mode="markers", name="Observé",
                            marker=dict(size=12, color=BLEU, line=dict(color="white", width=1)))
        fig.add_vline(x=W0, line=dict(color=GRIS, dash="dot"), annotation_text="W₀")
        if key == "ct":
            fig.update_yaxes(range=[0, max(ref["pwc_ct"].max(), ref["best_ct"].max()) * 1.4])
        layout(fig, xtitle="WIP (pièces)", ytitle=ytitle, height=380)
        tab.plotly_chart(fig, width="stretch")

o = obs.dropna()
if len(o):
    rows = []
    for r in o.itertuples():
        z = fp.zone_ligne(r.TH, r.WIP, rb, t0)
        ref1 = fp.ligne_reference(rb, t0, [r.WIP])
        rows.append({"WIP": r.WIP, "TH observé": r.TH, "TH meilleur cas": float(ref1["best_th"][0]),
                     "TH PWC": float(ref1["pwc_th"][0]), "CT observé (Little)": r.WIP / r.TH if r.TH else np.nan,
                     "Zone": {"bonne": "Bonne (au-dessus du PWC)", "mauvaise": "Mauvaise (sous le PWC)",
                              "impossible": "Impossible (au-dessus du meilleur cas) : vérifier r_b, T₀ ou la mesure"}[z]})
    st.dataframe(pd.DataFrame(rows).round(4), hide_index=True, width="stretch")
    n_bad = sum(r["Zone"].startswith("Mauvaise") for r in rows)
    if n_bad:
        box(f"<b>{n_bad} point(s) sous le pire cas pratique</b> : la ligne fait moins bien qu'une ligne équilibrée à "
            "temps exponentiels. Il y a des gains importants à chercher (variabilité, pannes, lots, déséquilibre).")
    else:
        box("Tous les points sont au-dessus du pire cas pratique : la ligne est dans la « bonne » zone. "
            "L'écart restant au meilleur cas vient de la variabilité.", "ok")

method("""
**Loi de Little** (régime stable, moyennes sur longue période) : $\\;WIP = TH \\times CT$.

**Meilleur cas** (aucune variabilité) : $W_0 = r_b T_0$,
$CT = T_0$ et $TH = w/T_0$ si $w \\le W_0$ ; $CT = w/r_b$ et $TH = r_b$ sinon.

**Pire cas** : $CT = w\\,T_0$, $TH = 1/T_0$ (les pièces circulent en un seul lot).

**Pire cas pratique (PWC)** (postes équilibrés, une machine, temps exponentiels) :
$CT = T_0 + \\dfrac{w-1}{r_b}$, $\\quad TH = \\dfrac{w}{W_0 + w - 1}\\, r_b$.

Référence : Hopp W. J., Spearman M. L., *Factory Physics*, chap. 7.
""")
