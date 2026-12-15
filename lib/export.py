"""Téléchargement des résultats de la page en cours (CSV et Excel), pour toutes les pages du site.

Principe : pendant l'exécution d'une page, on enregistre ce qu'elle affiche comme résultat
(indicateurs `st.metric`, encadrés de conclusion `box`, notes `st.caption`, tableaux `st.dataframe` / `st.table`),
puis `render` place deux boutons de téléchargement dans la barre latérale.
Aucune page n'a besoin d'être modifiée : l'enregistrement se fait dans `install`, appelé par app.py.
"""
from __future__ import annotations

import datetime as _dt
import html
import io
import re
import unicodedata

import pandas as pd
import streamlit as st
from streamlit.delta_generator import DeltaGenerator

_KEY = "_export_page"
_MAX_ROWS = 20000
_installed = False


# ───────────────────────────── Collecte ─────────────────────────────

def _store():
    try:
        return st.session_state.setdefault(_KEY, _empty())
    except Exception:  # noqa: BLE001  (hors d'une exécution Streamlit)
        return None


def _empty():
    return dict(title="", items=[], tables=[])


def start():
    """À appeler au début de chaque exécution : vide la collecte de la page précédente."""
    st.session_state[_KEY] = _empty()


def set_title(title: str):
    s = _store()
    if s is not None:
        s["title"] = title


def _clean(text) -> str:
    t = str(text)
    t = re.sub(r"<br\s*/?>", " — ", t)
    t = re.sub(r"<[^>]+>", "", t)
    t = t.replace("**", "").replace("`", "")
    return re.sub(r"\s+", " ", html.unescape(t)).strip()


def add_item(kind: str, label, value=""):
    s = _store()
    if s is not None:
        s["items"].append((kind, _clean(label), _clean(value)))


def add_table(data, name: str | None = None):
    s = _store()
    if s is None or data is None:
        return
    try:
        if hasattr(data, "data") and isinstance(getattr(data, "data"), pd.DataFrame):   # Styler
            data = data.data
        df = data.copy() if isinstance(data, pd.DataFrame) else pd.DataFrame(data)
    except Exception:  # noqa: BLE001
        return
    if df.empty:
        return
    s["tables"].append((name or f"Tableau {len(s['tables']) + 1}", df.head(_MAX_ROWS)))


def install():
    """Branche la collecte sur st.metric, st.dataframe, st.table et st.caption (une seule fois par processus)."""
    global _installed
    if _installed:
        return
    _installed = True

    def wrap_cls(name, rec):
        orig = getattr(DeltaGenerator, name)

        def f(self, *a, **k):
            try:
                rec(*a, **k)
            except Exception:  # noqa: BLE001
                pass
            return orig(self, *a, **k)

        f.__doc__ = orig.__doc__
        setattr(DeltaGenerator, name, f)

    def wrap_mod(name, rec):
        orig = getattr(st, name)

        def f(*a, **k):
            try:
                rec(*a, **k)
            except Exception:  # noqa: BLE001
                pass
            return orig(*a, **k)

        f.__doc__ = orig.__doc__
        setattr(st, name, f)

    rec_metric = lambda label, value=None, *a, **k: add_item("Résultat", label, value)  # noqa: E731
    rec_df = lambda data=None, *a, **k: add_table(data)  # noqa: E731
    rec_caption = lambda body="", *a, **k: add_item("Note", body)  # noqa: E731
    for name, rec in (("metric", rec_metric), ("dataframe", rec_df), ("table", rec_df), ("caption", rec_caption)):
        wrap_mod(name, rec)      # st.metric(...) : méthode liée au conteneur principal
        wrap_cls(name, rec)      # colonnes, onglets, expanders, barre latérale


# ───────────────────────────── Fichiers ─────────────────────────────

_NUM = re.compile(r"^[-−+]?\d[\d\s]*([.,]\d+)?(e[-+]?\d+)?\s*%?$", re.I)


def _fr(v: str) -> str:
    """Nombre au format français (virgule décimale) pour Excel ; texte inchangé sinon."""
    v = str(v)
    return v.replace(".", ",").replace("−", "-") if _NUM.match(v.strip()) else v


def _slug(text: str) -> str:
    t = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"[^A-Za-z0-9]+", "_", t).strip("_")[:50] or "resultats"


def _summary(s, stamp) -> pd.DataFrame:
    rows = [("Page", s["title"], ""), ("Date", stamp, "")]
    rows += [(k, lab, val) for k, lab, val in s["items"] if lab or val]
    return pd.DataFrame(rows, columns=["Type", "Libellé", "Valeur"])


def to_csv(s, stamp) -> bytes:
    out = io.StringIO()
    summ = _summary(s, stamp)
    summ["Valeur"] = summ["Valeur"].map(_fr)
    summ.to_csv(out, sep=";", index=False)
    for name, df in s["tables"]:
        out.write(f"\n{name}\n")
        df.to_csv(out, sep=";", decimal=",", index=not isinstance(df.index, pd.RangeIndex))
    return out.getvalue().encode("utf-8-sig")


def to_xlsx(s, stamp) -> bytes:
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as w:
        _summary(s, stamp).to_excel(w, sheet_name="Résultats", index=False)
        used = {"Résultats"}
        for name, df in s["tables"]:
            sheet = re.sub(r"[\[\]:*?/\\]", "", name)[:31] or "Tableau"
            while sheet in used:
                sheet = sheet[:28] + f"_{len(used)}"
            used.add(sheet)
            df.to_excel(w, sheet_name=sheet, index=not isinstance(df.index, pd.RangeIndex))
    return buf.getvalue()


def render(container):
    """Boutons de téléchargement des résultats de la page, dans `container` (barre latérale)."""
    s = st.session_state.get(_KEY)
    if not s or not (s["items"] or s["tables"]):
        return
    n_res = sum(k == "Résultat" for k, *_ in s["items"])
    stamp = _dt.datetime.now().strftime("%Y-%m-%d %H:%M")
    base = f"{_slug(s['title'])}_{_dt.date.today():%Y-%m-%d}"
    with container:
        st.markdown("**Résultats de cette page**")
        c1, c2 = st.columns(2)
        c1.download_button("CSV", to_csv(s, stamp), f"{base}.csv", "text/csv", icon=":material/download:",
                           key="_export_csv", width="stretch", on_click="ignore")
        c2.download_button("Excel", to_xlsx(s, stamp), f"{base}.xlsx", icon=":material/table_view:",
                           key="_export_xlsx", width="stretch", on_click="ignore")
        st.caption(f"{n_res} indicateur(s), {len(s['tables'])} tableau(x), conclusions et notes. "
                   "Le CSV s'ouvre dans Excel (séparateur « ; », virgule décimale).")
