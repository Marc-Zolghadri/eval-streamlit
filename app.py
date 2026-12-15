"""Point d'entrée de la plateforme EVAL (Factory Physics) ISAE-Supméca.

Les pages sont découvertes automatiquement :
  pages/<NN_section>/_section.txt   -> première ligne = nom de la section dans le menu
  pages/<NN_section>/<NN_page>.py   -> une page ; son en-tête contient
        # titre: Nom affiché dans le menu
        # icone: :material/nom_icone:      (facultatif)
Les sections et les pages sont triées par leur préfixe numérique.
Pour ajouter une page, il suffit de déposer un fichier .py dans le bon dossier.
"""
from pathlib import Path
import re

import streamlit as st

from lib import export
from lib.ui import setup_page

ROOT = Path(__file__).parent
PAGES_DIR = ROOT / "pages"

setup_page()
export.install()   # collecte des résultats affichés, pour le bouton « Résultats de cette page »
export.start()


def _meta(path: Path) -> dict:
    meta = {}
    with open(path, encoding="utf-8") as f:
        for line in f.readlines()[:15]:
            m = re.match(r"#\s*(titre|icone)\s*:\s*(.+)", line.strip())
            if m:
                meta[m.group(1)] = m.group(2).strip()
    return meta


def _slug(path: Path) -> str:
    stem = re.sub(r"^\d+[_-]*", "", path.stem)
    return stem.replace("_", "-") or path.stem


def build_navigation() -> dict:
    nav = {"": [st.Page(str(PAGES_DIR / "accueil.py"), title="Accueil",
                        icon=":material/home:", default=True)]}
    used = set()
    for section_dir in sorted(p for p in PAGES_DIR.iterdir() if p.is_dir() and not p.name.startswith(("_", "."))):
        label_file = section_dir / "_section.txt"
        label = (label_file.read_text(encoding="utf-8").splitlines()[0].strip()
                 if label_file.exists() else re.sub(r"^\d+[_-]*", "", section_dir.name).replace("_", " ").capitalize())
        pages = []
        for f in sorted(section_dir.glob("*.py")):
            if f.name.startswith("_"):
                continue
            meta = _meta(f)
            slug = _slug(f)
            if slug in used:
                slug = f"{_slug(section_dir)}-{slug}"
            used.add(slug)
            pages.append(st.Page(str(f), title=meta.get("titre", f.stem),
                                 icon=meta.get("icone"), url_path=slug))
        if pages:
            nav[label] = pages
    return nav


pg = st.navigation(build_navigation(), expanded=False)
export_slot = st.sidebar.container()
st.session_state["_page_explications"] = pg.url_path   # lu par header() pour les onglets d'explication
try:
    pg.run()
finally:
    # aussi quand la page s'arrête par st.stop() : on propose ce qui a déjà été calculé
    export.render(export_slot)
    # mention de droits, en bas de la barre latérale (markdown : non collecté par l'export)
    st.sidebar.markdown(
        "<div style='font-size:.75rem;color:#6B6E7A;margin-top:1.5rem;line-height:1.35'>"
        "© 2026 Marc Zolghadri · ISAE-Supméca<br>"
        "Code : tous droits réservés.<br>"
        "Contenus pédagogiques : "
        "<a href='https://creativecommons.org/licenses/by-nc-nd/4.0/deed.fr' target='_blank'>CC BY-NC-ND 4.0</a>, "
        "sauf éléments de tiers.</div>",
        unsafe_allow_html=True)
