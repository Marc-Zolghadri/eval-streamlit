# titre: File d'attente à un poste
# icone: :material/queue:
import numpy as np
import plotly.graph_objects as go
import streamlit as st

from lib import fp
from lib.plots import layout
from lib.ui import header, box, method, fmt, ARDOISE, ORANGE, GRIS

header("File d'attente à un poste",
       "Modèles M/M/1, M/M/c, M/M/1/K et G/G/c : taux d'occupation, attente, temps de séjour et nombre de clients.")

MODELES = ["M/M/1", "M/M/c", "M/M/1/K (capacité limitée)", "G/G/c (approximation de Kingman)"]
left, right = st.columns([1, 2], gap="large")
with left:
    mod = st.selectbox("Modèle", MODELES, key="fs_mod")
    u = st.text_input("Unité de temps", "min", key="fs_u")
    lam = st.number_input(f"Taux d'arrivée λ (clients/{u})", 0.0001, value=0.8, step=0.05, format="%.4f", key="fs_lam")
    mu = st.number_input(f"Taux de service μ d'un serveur (clients/{u})", 0.0001, value=1.0, step=0.05,
                         format="%.4f", key="fs_mu", help="μ = 1 / temps moyen de service.")
    c, K, ca, ce = 1, None, 1.0, 1.0
    if mod in ("M/M/c", MODELES[3]):
        c = st.number_input("Nombre de serveurs c", 1, 50, 2 if mod == "M/M/c" else 1, key="fs_c")
    if mod.startswith("M/M/1/K"):
        K = st.number_input("Capacité K (clients, service compris)", 1, 200, 5, key="fs_k")
    if mod.startswith("G/G"):
        ca = st.number_input("cv des inter-arrivées c_a", 0.0, 5.0, 1.0, 0.05, key="fs_ca")
        ce = st.number_input("cv du temps de service c_e", 0.0, 5.0, 0.5, 0.05, key="fs_ce")

if mod == "M/M/1":
    r = fp.mmc(lam, mu, 1)
elif mod == "M/M/c":
    r = fp.mmc(lam, mu, int(c))
elif K is not None:
    r = fp.mm1k(lam, mu, int(K))
else:
    r = fp.ggc(lam, 1 / mu, ca ** 2, ce ** 2, int(c))

with right:
    if not r["stable"]:
        box(f"<b>ρ = λ / (c·μ) = {fmt(r['rho'], 4)} ≥ 1</b> : le poste ne peut pas absorber le flux. "
            "La file grandit sans limite ; il faut augmenter μ ou c, ou réduire λ.")
        st.stop()
    m = st.columns(3)
    m[0].metric("Taux d'occupation ρ", f"{r['rho'] * 100:.1f} %")
    m[1].metric("Attente moyenne W_q", f"{fmt(r['Wq'], 4)} {u}")
    m[2].metric("Séjour moyen W", f"{fmt(r['W'], 4)} {u}")
    m = st.columns(3)
    m[0].metric("Clients en attente L_q", fmt(r["Lq"], 4))
    m[1].metric("Clients dans le système L", fmt(r["L"], 4))
    if "Pattente" in r:
        m[2].metric("Probabilité d'attendre", f"{r['Pattente'] * 100:.1f} %")
    elif "Pbloc" in r:
        m[2].metric("Clients refusés", f"{r['Pbloc'] * 100:.2f} %", help=f"débit accepté λ_eff = {fmt(r['lam_eff'], 4)}")
    elif "V" in r:
        m[2].metric("V × U × T", f"{fmt(r['V'], 3)} × {fmt(r['U'], 3)} × {fmt(r['T'], 3)}")

    t1, t2 = st.tabs(["Temps de séjour selon la charge", "Nombre de clients P(N = n)"])
    rhos = np.linspace(0.02, 0.97, 80)
    fig = go.Figure()
    if mod.startswith("M/M/1/K"):
        ys = [fp.mm1k(x * mu, mu, int(K))["W"] for x in rhos]
        xs = rhos
        fig.add_scatter(x=xs * 100, y=ys, name="M/M/1/K", line=dict(color=ORANGE, width=3))
        fig.add_scatter(x=rhos * 100, y=[fp.mmc(x * mu, mu, 1)["W"] for x in rhos], name="M/M/1 (sans limite)",
                        line=dict(color=GRIS, dash="dot"))
        cur = lam / mu
        xlab = "Charge offerte λ/μ (%)"
    else:
        cc = int(c)
        if mod.startswith("G/G"):
            ys = [fp.ggc(x * cc * mu, 1 / mu, ca ** 2, ce ** 2, cc)["W"] for x in rhos]
            fig.add_scatter(x=rhos * 100, y=[fp.ggc(x * cc * mu, 1 / mu, 1, 1, cc)["W"] for x in rhos],
                            name="Même poste, temps exponentiels", line=dict(color=GRIS, dash="dot"))
        else:
            ys = [fp.mmc(x * cc * mu, mu, cc)["W"] for x in rhos]
        fig.add_scatter(x=rhos * 100, y=ys, name=mod, line=dict(color=ORANGE, width=3))
        cur = r["rho"]
        xlab = "Taux d'occupation ρ (%)"
    if cur < 0.97:
        fig.add_scatter(x=[cur * 100], y=[r["W"]], mode="markers", name="Point actuel", marker=dict(size=13, color=ARDOISE))
    layout(fig, xtitle=xlab, ytitle=f"W ({u})", height=360)
    fig.update_yaxes(range=[0, max(r["W"] * 3, 5 / mu)])
    t1.plotly_chart(fig, width="stretch")
    if mod.startswith("G/G"):
        t2.info("La distribution du nombre de clients n'a pas de formule simple pour une file G/G/c.")
    else:
        if K is not None:
            pn = r["pn"]
        else:
            nmax = int(max(10, min(80, r["L"] * 4 + c + 5)))
            pn = fp.mmc_pn(lam, mu, int(c), nmax)
        fig = go.Figure(go.Bar(x=np.arange(len(pn)), y=pn, marker_color=ARDOISE))
        layout(fig, xtitle="n (clients dans le système)", ytitle="P(N = n)", legend=False, height=360)
        t2.plotly_chart(fig, width="stretch")

box(f"En moyenne, un client attend <b>{fmt(r['Wq'], 3)} {u}</b> puis est servi en <b>{fmt(1 / mu, 3)} {u}</b> : "
    f"l'attente représente <b>{r['Wq'] / r['W'] * 100:.0f} %</b> du temps passé au poste. "
    f"Contrôle par la loi de Little : L = λ_eff·W = {fmt(r['L'], 4)}.")

method("""
Notation de Kendall **A/S/c/K** : loi des arrivées / loi de service / nombre de serveurs / capacité.
M = markovien (exponentiel), G = loi générale.

- **M/M/1** : $\\rho = \\lambda/\\mu$, $L = \\rho/(1-\\rho)$, $W = 1/(\\mu - \\lambda)$, $W_q = \\rho/(\\mu-\\lambda)$.
- **M/M/c** : $a = \\lambda/\\mu$, $\\rho = a/c$ ; probabilité d'attendre $C(c,a)$ (formule d'Erlang C),
  $W_q = C(c,a)/(c\\mu - \\lambda)$.
- **M/M/1/K** : $p_n = \\dfrac{(1-a)a^n}{1-a^{K+1}}$ ; les clients arrivant quand $N = K$ sont perdus ;
  $\\lambda_{eff} = \\lambda(1-p_K)$.
- **G/G/c** (Kingman–Sakasegawa) : $W_q \\approx \\dfrac{c_a^2+c_e^2}{2}\\cdot\\dfrac{\\rho^{\\sqrt{2(c+1)}-1}}{c(1-\\rho)}\\cdot\\dfrac1\\mu$.
- Dans tous les cas : $W = W_q + 1/\\mu$, $L = \\lambda_{eff} W$, $L_q = \\lambda_{eff} W_q$ (loi de Little).
""")
