"""Onglets d'explication de chaque page : « Outil », « Concepts de base », « Pour aller plus loin ».

Les textes sont dans explications/<adresse-de-la-page>.md (Markdown, formules entre $…$ ou $$…$$).
Un fichier contient deux parties, chacune introduite par un titre de niveau 1 :

    # Concepts de base
    …
    # Pour aller plus loin
    …

Pour corriger un texte, il suffit de modifier le fichier .md : le code n'a pas à changer.
Si une page n'a pas de fichier, elle s'affiche sans onglets.
"""
from pathlib import Path
import re

import streamlit as st

DIR = Path(__file__).resolve().parent.parent / "explications"
BASE, PLUS = "Concepts de base", "Pour aller plus loin"
CLE = "_page_explications"   # adresse de la page en cours, posée par app.py


@st.cache_data(show_spinner=False)
def _lire(slug: str, mtime: float) -> dict:
    texte = (DIR / f"{slug}.md").read_text(encoding="utf-8")
    parties, courant = {}, None
    for ligne in texte.splitlines():
        m = re.match(r"^#\s+(.+?)\s*$", ligne)
        if m and m.group(1).strip() in (BASE, PLUS):
            courant = m.group(1).strip()
            parties[courant] = []
        elif courant:
            parties[courant].append(ligne)
    return {k: "\n".join(v).strip() for k, v in parties.items()}


def charger(slug: str) -> dict | None:
    f = DIR / f"{slug}.md"
    if not slug or not f.exists():
        return None
    return _lire(slug, f.stat().st_mtime)


def ouvrir_onglets():
    """Appelé par header() : crée les trois onglets et place la suite de la page dans « Outil »."""
    slug = st.session_state.pop(CLE, None)
    textes = charger(slug) if slug else None
    if not textes:
        return
    outil, base, plus = st.tabs([":material/build: Outil", f":material/school: {BASE}",
                                 f":material/science: {PLUS}"])
    with base:
        st.markdown(textes.get(BASE, "_À rédiger._"))
    with plus:
        st.markdown(textes.get(PLUS, "_À rédiger._"))
    # la suite du script de la page s'écrit dans l'onglet « Outil »
    outil.__enter__()
