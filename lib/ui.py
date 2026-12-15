"""Mise en page commune : thème, logo, en-têtes, encadrés de résultats."""
from pathlib import Path

import streamlit as st

from lib import export

ASSETS = Path(__file__).resolve().parent.parent / "assets"

# Palette ISAE-Supméca + couleurs d'appoint pour les graphiques
ARDOISE = "#474C5A"
ORANGE = "#FF6E39"
ORANGE_FONCE = "#C8461A"
GRIS = "#8F919A"
GRIS_CLAIR = "#E8E8EC"
BLEU = "#2F6DB5"      # 2e série (lisible à côté de l'orange)
VERT = "#2E8B57"
ROUGE = "#C0392B"

_CSS = f"""
<style>
h1, h2, h3 {{ color: {ARDOISE}; }}
h1 {{ border-bottom: 3px solid {ORANGE}; padding-bottom: .3rem; }}
.ss-sub {{ color: #5F6270; font-size: 1.05rem; margin-top: .2rem; margin-bottom: 1.2rem; }}
.block-container {{ padding-top: 2.2rem; }}
.ss-box {{ border-left: 5px solid {ORANGE}; background: #FFF5F0; padding: .8rem 1rem;
          border-radius: .3rem; margin: .6rem 0; }}
.ss-box.ok {{ border-left-color: {VERT}; background: #EFF8F2; }}
.ss-box.info {{ border-left-color: {ARDOISE}; background: #F3F3F6; }}
.ss-card {{ border: 1px solid #DCDDE3; border-top: 4px solid {ORANGE}; border-radius: .4rem;
           padding: .8rem 1rem; height: 100%; background: white; }}
.ss-card h4 {{ margin: 0 0 .3rem 0; color: {ARDOISE}; }}
.ss-card p {{ margin: 0; color: #5F6270; font-size: .92rem; }}
.ss-letter {{ display:inline-block; background:{ORANGE}; color:white; font-weight:700;
             border-radius:.3rem; padding:0 .45rem; margin-right:.4rem; }}
footer {{ visibility: hidden; }}
</style>
"""


def setup_page():
    st.set_page_config(page_title="Factory Physics · EVAL · ISAE-Supméca", page_icon=":material/factory:",
                       layout="wide", initial_sidebar_state="expanded")
    st.logo(str(ASSETS / "logo_isae_supmeca.svg"), size="large")
    st.markdown(_CSS, unsafe_allow_html=True)


def header(title: str, subtitle: str = ""):
    export.set_title(title)
    st.title(title)
    if subtitle:
        st.markdown(f"<div class='ss-sub'>{subtitle}</div>", unsafe_allow_html=True)
    from lib.explications import ouvrir_onglets
    ouvrir_onglets()   # onglets Outil / Concepts de base / Pour aller plus loin, si la page a un texte


def box(text: str, kind: str = ""):
    """Encadré coloré. kind = '' (orange, résultat), 'ok' (vert), 'info' (ardoise)."""
    export.add_item("Conclusion", text)
    st.markdown(f"<div class='ss-box {kind}'>{text}</div>", unsafe_allow_html=True)


def method(md: str, title: str = "Méthode et formules"):
    with st.expander(title, icon=":material/functions:"):
        st.markdown(md)


def fmt(x, d: int = 4) -> str:
    """Format numérique lisible (notation scientifique pour les très petites valeurs)."""
    try:
        x = float(x)
    except (TypeError, ValueError):
        return str(x)
    if x != x:
        return "—"
    if x == 0:
        return "0"
    if abs(x) < 1e-4 or abs(x) >= 1e7:
        return f"{x:.3e}"
    return f"{x:.{d}f}".rstrip("0").rstrip(".") if d > 0 else f"{x:.0f}"


def fmt_p(p: float) -> str:
    return "< 0.0001" if p < 1e-4 else f"{p:.4f}"


def decision(p: float, alpha: float, h0: str, ha: str):
    """Affiche la décision d'un test d'hypothèse avec une phrase de conclusion."""
    if p <= alpha:
        box(f"<b>p-value = {fmt_p(p)} ≤ α = {alpha}</b> → on <b>rejette H₀</b>.<br>"
            f"Les données apportent une preuve statistiquement significative que {ha}.")
    else:
        box(f"<b>p-value = {fmt_p(p)} > α = {alpha}</b> → on <b>ne rejette pas H₀</b>.<br>"
            f"Les données ne permettent pas de conclure que {ha} "
            f"(cela ne prouve pas pour autant que {h0}).", "info")


def card(title: str, text: str):
    st.markdown(f"<div class='ss-card'><h4>{title}</h4><p>{text}</p></div>", unsafe_allow_html=True)


def alpha_input(key: str, default: float = 0.05, label: str = "Niveau de signification α"):
    return st.select_slider(label, options=[0.001, 0.01, 0.025, 0.05, 0.10], value=default, key=key)


def conf_input(key: str, default: float = 0.95):
    return st.select_slider("Niveau de confiance", options=[0.80, 0.90, 0.95, 0.98, 0.99, 0.999],
                            value=default, format_func=lambda v: f"{v*100:g} %", key=key)


_ROOT = Path(__file__).resolve().parent.parent


def link(page: str, label: str, icon: str = ":material/arrow_forward:"):
    """Lien vers une page ; ignoré silencieusement si la page n'existe pas (encore)."""
    if (_ROOT / page).exists():
        st.page_link(page, label=label, icon=icon)
