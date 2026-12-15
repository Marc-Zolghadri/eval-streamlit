# titre: Chaîne de Markov
# icone: :material/account_tree:
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from lib import fp
from lib.plots import layout
from lib.ui import header, box, method, fmt, ARDOISE, ORANGE, BLEU, VERT, GRIS

header("Chaîne de Markov",
       "États d'une machine ou d'un système : régime permanent, évolution dans le temps, disponibilité "
       "et temps moyen pour atteindre un état.")

PAL = [ARDOISE, ORANGE, BLEU, VERT, GRIS, "#8E44AD", "#16A085", "#D35400", "#2C3E50", "#7F8C8D"]

c1, c2, c3 = st.columns([1.3, 1, 2], vertical_alignment="bottom")
typ = c1.radio("Type de chaîne", ["Temps continu (taux)", "Temps discret (probabilités)"], key="mk_t")
continu = typ.startswith("Temps continu")
n = c2.number_input("Nombre d'états", 2, 10, 3, key="mk_n")

if n == 3 and continu:
    noms, M = ["Marche", "Panne", "Réglage"], [[0, 0.02, 0.01], [0.2, 0, 0], [0.1, 0, 0]]
    c3.caption("Exemple : machine qui tombe en panne en moyenne toutes les 50 min (taux 0,02/min), part en réglage "
               "toutes les 100 min, se répare en 5 min et se règle en 10 min.")
elif n == 3:
    noms, M = ["Marche", "Panne", "Réglage"], [[0.97, 0.02, 0.01], [0.2, 0.8, 0], [0.1, 0, 0.9]]
    c3.caption("Exemple : état de la machine relevé à chaque minute ; chaque ligne somme à 1.")
else:
    noms = [f"État {i + 1}" for i in range(n)]
    if continu:
        M = [[0.0 if j == i else (0.1 if j == (i + 1) % n else 0.0) for j in range(n)] for i in range(n)]
    else:
        M = [[0.5 if j == i else (0.5 if j == (i + 1) % n else 0.0) for j in range(n)] for i in range(n)]

left, right = st.columns([1, 1.6], gap="large")
with left:
    noms_df = st.data_editor(pd.DataFrame({"État": noms}), key=f"mk_noms_{n}", hide_index=True,
                             width="stretch", num_rows="fixed")
    noms = [str(x) if str(x).strip() else f"État {i + 1}" for i, x in enumerate(noms_df["État"])]
    st.markdown("**Taux de transition** (par unité de temps ; la diagonale est calculée)" if continu
                else "**Matrice de transition P** (chaque ligne somme à 1)")
    Mdf = pd.DataFrame(M, columns=[f"→ {x}" for x in noms])
    Mdf.insert(0, "De", noms)
    Me = st.data_editor(Mdf, key=f"mk_m_{typ}_{n}_{'|'.join(noms)}", hide_index=True, width="stretch",
                        disabled=["De"], num_rows="fixed",
                        column_config={c: st.column_config.NumberColumn(min_value=0.0, format="%.4f") for c in Mdf.columns[1:]})
    A = Me.iloc[:, 1:].fillna(0).to_numpy(float)
    if continu:
        Q = fp.generateur(A)
    else:
        if not fp.est_stochastique(A):
            sums = A.sum(axis=1)
            st.error("Chaque ligne doit sommer à 1 : " + ", ".join(f"{noms[i]} = {sums[i]:.3f}" for i in range(n)))
            st.stop()
        Q = A
    bons = st.multiselect("États productifs (pour la disponibilité)", noms, default=[noms[0]], key=f"mk_ok_{n}")
    init = st.selectbox("État de départ", noms, key=f"mk_init_{n}")

pi = fp.regime_permanent_continu(Q) if continu else fp.regime_permanent_discret(Q)
with right:
    dispo = sum(pi[noms.index(b)] for b in bons)
    m = st.columns(3)
    m[0].metric("Disponibilité (régime permanent)", f"{dispo * 100:.2f} %")
    if continu:
        sortie = -np.diag(Q)
        i0 = noms.index(init)
        m[1].metric(f"Durée moyenne en « {init} »", f"{fmt(1 / sortie[i0], 4) if sortie[i0] > 0 else '∞'}")
        m[2].metric("Visites de « " + init + " » par unité de temps", fmt(pi[i0] * sortie[i0], 4))
    fig = go.Figure(go.Bar(x=noms, y=pi, marker_color=[PAL[i % len(PAL)] for i in range(n)],
                           text=[f"{p * 100:.2f} %" for p in pi], textposition="outside"))
    layout(fig, title="Probabilités en régime permanent π", ytitle="π", legend=False, height=320)
    fig.update_yaxes(range=[0, min(1.05, pi.max() * 1.25)])
    st.plotly_chart(fig, width="stretch")

    p0 = np.zeros(n)
    p0[noms.index(init)] = 1
    if continu:
        sortie = -np.diag(Q)
        tmax_def = float(min(5000.0, 6 / max(1e-6, np.sort(sortie[sortie > 0])[0]) if (sortie > 0).any() else 100))
        tmax = st.slider("Horizon tracé", 1.0, max(10.0, tmax_def * 3), tmax_def, key=f"mk_h_{n}")
        ts, ev = fp.evolution_continue(Q, p0, tmax)
        xt = "Temps"
    else:
        steps = st.slider("Nombre de pas tracés", 5, 300, 60, key=f"mk_h_{n}")
        ev = fp.evolution_discrete(Q, p0, steps)
        ts = np.arange(len(ev))
        xt = "Pas n"
    fig = go.Figure()
    for i in range(n):
        fig.add_scatter(x=ts, y=ev[:, i], name=noms[i], line=dict(color=PAL[i % len(PAL)], width=2.5))
        fig.add_hline(y=pi[i], line=dict(color=PAL[i % len(PAL)], dash="dot", width=1))
    layout(fig, title=f"Évolution des probabilités depuis « {init} »", xtitle=xt, ytitle="Probabilité", height=340)
    st.plotly_chart(fig, width="stretch")

st.markdown("#### Temps moyen pour atteindre un état")
cible = st.selectbox("État à atteindre", noms, index=min(1, n - 1), key=f"mk_c_{n}")
try:
    mfp = fp.temps_premier_passage(Q, noms.index(cible), continu)
    t = pd.DataFrame({"Depuis": noms, "Temps moyen" if continu else "Nombre moyen de pas": mfp})
    t = t[t["Depuis"] != cible]
    st.dataframe(t.round(4), hide_index=True, width="stretch")
    ic = noms.index(cible)
    retour = 1 / (pi[ic] * -Q[ic, ic]) if continu and Q[ic, ic] < 0 and pi[ic] > 0 else (1 / pi[ic] if pi[ic] > 0 else np.inf)
    st.caption(f"Temps moyen de retour en « {cible} » une fois qu'on l'a quitté : {fmt(retour, 4)}"
               + (" (en pas)" if not continu else ""))
except np.linalg.LinAlgError:
    st.info(f"« {cible} » n'est pas accessible depuis tous les états.")

box(f"À long terme, le système est <b>{dispo * 100:.1f} %</b> du temps dans les états productifs "
    f"({', '.join(bons) or 'aucun choisi'}). Ce taux multiplie la capacité nominale du poste.")

method("""
**Temps discret** : $P_{ij}$ = probabilité de passer de $i$ à $j$ en un pas. Distribution au pas $n$ :
$p(n) = p(0)\\,P^n$ ; régime permanent : $\\pi P = \\pi$, $\\sum \\pi_i = 1$.

**Temps continu** : $q_{ij}$ = taux de transition de $i$ vers $j$ ; $q_{ii} = -\\sum_{j\\ne i} q_{ij}$.
$p(t) = p(0)\\,e^{Qt}$ ; régime permanent : $\\pi Q = 0$, $\\sum \\pi_i = 1$.
La durée de séjour dans l'état $i$ suit une loi exponentielle de moyenne $1/|q_{ii}|$.

**Temps moyen de premier passage** vers $k$ : $m = (I - P_{\\bar k})^{-1}\\mathbf 1$ (discret) ou
$m = (-Q_{\\bar k})^{-1}\\mathbf 1$ (continu), où $\\bar k$ retire la ligne et la colonne de $k$.

**Machine marche/panne** : disponibilité $A = \\dfrac{MTBF}{MTBF + MTTR}$ ; temps opératoire effectif
$t_e = t_0 / A$ (voir la page *Ligne de production et goulot*).
""")
