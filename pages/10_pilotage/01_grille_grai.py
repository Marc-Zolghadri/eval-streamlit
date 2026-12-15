# titre: Grille GRAI
# icone: :material/grid_on:
import html
import io
import json

import pandas as pd
import streamlit as st

from lib.ui import header, box, method, ARDOISE, ORANGE

header("Grille GRAI", "Décrire le système de pilotage : fonctions en colonnes, niveaux de décision (horizon H, "
       "période P) en lignes, puis les centres de décision dans les cellules.")

K = "grai"


def vierge():
    cols = [("Infos externes", "IE", True), ("Gérer les produits – Acheter", "AC", False),
            ("Gérer les produits – Approvisionner", "AP", False), ("Planifier la production", "PL", False),
            ("Gérer les ressources", "GR", False), ("Livrer", "LI", False), ("Infos internes", "2I", True)]
    rows = [("", "", "60"), ("", "", "50"), ("", "", "40"), ("", "", "30"), ("", "", "20"),
            ("", "", "10 – temps réel")]
    return dict(cols=[dict(Nom=n, Code=c, Info=i) for n, c, i in cols],
                rows=[dict(H=h, P=p, Repère=r) for h, p, r in rows],
                cells=[[""] * len(cols) for _ in rows])


def lean():
    s = dict(cols=[dict(Nom=n, Code=c, Info=i) for n, c, i in [
        ("Infos externes", "IE", True), ("Acheter", "AC", False), ("Approvisionner (stock central, kitting)", "AP", False),
        ("Planifier la production", "PL", False), ("Gérer les ressources", "GR", False), ("Livrer", "LI", False),
        ("Infos internes", "2I", True)]],
        rows=[dict(H=h, P=p, Repère=r) for h, p, r in [("1 an", "3 mois", "40"), ("3 mois", "1 mois", "30"),
                                                        ("1 mois", "1 semaine", "20"), ("1 semaine", "1 jour", "10"),
                                                        ("", "", "Temps réel")]])
    c = [[""] * 7 for _ in range(5)]
    c[0][0] = "Prévisions de commandes avions"; c[0][1] = "DC: Choix et contrats fournisseurs Sfax / Toulouse"
    c[0][3] = "DC: Plan directeur – cadence des lignes A/B/C"; c[0][4] = "DC: Dimensionnement des lignes et effectifs"
    c[0][6] = "Capacité historique des lignes"
    c[1][1] = "DC: Commandes ouvertes fournisseurs"; c[1][2] = "DC: Niveaux du stock central"; c[1][3] = "DC: PDP par ligne"
    c[1][6] = "Taux de rebut au contrôle qualité"
    c[2][0] = "Commandes fermes"; c[2][2] = "DC: Lancement des kits"; c[2][3] = "DC: Ordonnancement hebdomadaire"
    c[2][4] = "DC: Affectation des opérateurs aux postes"; c[2][5] = "DC: Planning de livraison client"
    c[3][2] = "DC: Tournées du chariot"; c[3][3] = "DC: Séquence de lancement du jour"; c[3][5] = "DC: Expéditions du jour"
    c[3][6] = "En-cours par poste"
    c[4][4] = "Montage aux postes, contrôle qualité"; c[4][6] = "Pannes, manques de pièces"
    s["cells"] = c
    return s


if K not in st.session_state:
    st.session_state[K] = vierge()
    st.session_state[K + "_v"] = 0


def bump():
    st.session_state[K + "_v"] += 1


def remplacer(d):
    """Remplace toute la grille (modèle chargé ou fichier importé) avant la création des widgets."""
    st.session_state[K] = d
    st.session_state[f"{K}_nc"], st.session_state[f"{K}_nr"] = len(d["cols"]), len(d["rows"])
    bump()


if K + "_attente" in st.session_state:
    remplacer(st.session_state.pop(K + "_attente"))
S = st.session_state[K]


def resize(nc, nr):
    while len(S["cols"]) < nc:
        S["cols"].append(dict(Nom=f"Colonne {len(S['cols']) + 1}", Code="", Info=False))
        for r in S["cells"]:
            r.append("")
    del S["cols"][nc:]
    for r in S["cells"]:
        del r[nc:]
    while len(S["rows"]) < nr:
        S["rows"].append(dict(H="", P="", Repère=""))
        S["cells"].append([""] * nc)
    del S["rows"][nr:]
    del S["cells"][nr:]


def col_label(c, i):
    return f"{c['Nom'] or 'Colonne ' + str(i + 1)}" + (f" ({c['Code']})" if c["Code"] else "")


def row_label(r, i):
    hp = f"H={r['H']} · P={r['P']}" if (r["H"] or r["P"]) else ""
    rep = f"({r['Repère']})" if r["Repère"] else f"Niveau {i + 1}"
    return f"{hp}  {rep}".strip()


def is_dc(t: str) -> bool:
    return t.strip().upper().startswith(("DC:", "DC "))


# ── Barre de réglage ──
c1, c2, c3, c4 = st.columns([1, 1, 2, 1], vertical_alignment="bottom")
st.session_state.setdefault(f"{K}_nc", len(S["cols"]))
st.session_state.setdefault(f"{K}_nr", len(S["rows"]))
nc = c1.number_input("Nombre de colonnes", 1, 14, key=f"{K}_nc")
nr = c2.number_input("Nombre de lignes", 1, 14, key=f"{K}_nr")
modele = c3.selectbox("Modèle", ["Grille GRAI vierge (modèle du cours)", "Exemple : atelier lean lab (lignes A/B/C)"],
                      key=f"{K}_mod")
c4.button("Charger le modèle", icon=":material/restart_alt:", width="stretch",
          on_click=lambda: remplacer(vierge() if st.session_state[f"{K}_mod"].startswith("Grille") else lean()))
if nc != len(S["cols"]) or nr != len(S["rows"]):
    resize(int(nc), int(nr))
    bump()
v = st.session_state[K + "_v"]

# ── En-têtes ──
with st.expander("Noms des colonnes et des lignes", icon=":material/edit:", expanded=False):
    e1, e2 = st.columns(2, gap="large")
    with e1:
        st.markdown("**Colonnes (fonctions)** · cochez *Info* pour une colonne d'informations (grisée).")
        dc = st.data_editor(pd.DataFrame(S["cols"]), key=f"{K}_cols_{v}", hide_index=True, width="stretch",
                            num_rows="fixed", column_config={"Nom": st.column_config.TextColumn(width="large"),
                                                             "Code": st.column_config.TextColumn(width="small"),
                                                             "Info": st.column_config.CheckboxColumn(width="small")})
    with e2:
        st.markdown("**Lignes (niveaux de décision)** · horizon H, période P et repère (60, 50… 10).")
        dr = st.data_editor(pd.DataFrame(S["rows"]), key=f"{K}_rows_{v}", hide_index=True, width="stretch",
                            num_rows="fixed")
    newc = [dict(Nom=str(r.Nom or ""), Code=str(r.Code or ""), Info=bool(r.Info)) for r in dc.itertuples()]
    newr = [dict(H=str(r.H or ""), P=str(r.P or ""), Repère=str(r.Repère or "")) for r in dr.itertuples()]
    if newc != S["cols"] or newr != S["rows"]:
        S["cols"], S["rows"] = newc, newr

# ── Saisie des cellules ──
st.markdown("#### Remplir la grille")
st.caption("Cliquez dans une cellule pour écrire. Commencez par « DC: » pour un centre de décision : "
           "il sera encadré en orange dans la grille mise en forme ci-dessous.")
labels_c = [col_label(c, i) for i, c in enumerate(S["cols"])]
labels_r = [row_label(r, i) for i, r in enumerate(S["rows"])]
# libellés uniques pour l'éditeur
seen, uc = {}, []
for lab in labels_c:
    seen[lab] = seen.get(lab, 0) + 1
    uc.append(lab if seen[lab] == 1 else f"{lab} #{seen[lab]}")
grid = pd.DataFrame(S["cells"], columns=uc)
grid.insert(0, "Niveau", labels_r)
ed = st.data_editor(grid, key=f"{K}_grid_{v}_{hash(tuple(uc + labels_r))}", hide_index=True,
                    width="stretch", disabled=["Niveau"], num_rows="fixed",
                    column_config={"Niveau": st.column_config.TextColumn(width="small", pinned=True),
                                   **{c: st.column_config.TextColumn(width="medium") for c in uc}})
S["cells"] = [[("" if pd.isna(x) else str(x)) for x in row] for row in ed[uc].values.tolist()]

# ── Grille mise en forme ──
st.markdown("#### Grille mise en forme")
w = max(110, int(1000 / max(1, len(S["cols"]))))
th = "".join(f"<th class='{'gi' if c['Info'] else ''}' style='min-width:{w}px'>{html.escape(c['Nom'])}"
             f"{'<br><small>(' + html.escape(c['Code']) + ')</small>' if c['Code'] else ''}</th>" for c in S["cols"])
body = ""
for i, r in enumerate(S["rows"]):
    lv = (f"H = {html.escape(r['H'])}<br>P = {html.escape(r['P'])}<br>" if (r["H"] or r["P"] or r["Repère"].isdigit()) else "")
    lv += f"<small>({html.escape(r['Repère'])})</small>" if r["Repère"] else ""
    tds = ""
    for j, c in enumerate(S["cols"]):
        t = S["cells"][i][j]
        dcell = is_dc(t)
        txt = html.escape(t[3:].strip() if dcell else t).replace("\n", "<br>")
        inner = f"<div class='dc'>{txt}</div>" if dcell else txt
        tds += f"<td class='{'gi' if c['Info'] else ''}'>{inner}</td>"
    body += f"<tr><th class='lv'>{lv}</th>{tds}</tr>"
st.markdown(f"""
<style>
.grai {{ border-collapse: collapse; width: 100%; font-size: .88rem; background: white; }}
.grai th, .grai td {{ border: 1px solid #9a9ca6; padding: 6px; vertical-align: top; }}
.grai thead th {{ text-align: center; vertical-align: middle; color: {ARDOISE}; height: 70px; }}
.grai .gi {{ background: #D4D5DA; }}
.grai .lv {{ width: 90px; text-align: center; vertical-align: middle; font-weight: 600; color: {ARDOISE}; font-size: .8rem; }}
.grai td {{ height: 80px; }}
.grai .dc {{ border: 2px solid {ORANGE}; background: #FFF5F0; border-radius: 4px; padding: 4px 6px; font-weight: 600; }}
</style>
<div style="overflow-x:auto"><table class="grai"><thead><tr><th></th>{th}</tr></thead><tbody>{body}</tbody></table></div>
""", unsafe_allow_html=True)

n_dc = sum(is_dc(t) for row in S["cells"] for t in row)
n_rem = sum(bool(t.strip()) for row in S["cells"] for t in row)
box(f"<b>{n_dc} centre(s) de décision</b> et <b>{n_rem - n_dc} information(s) ou activité(s)</b> "
    f"sur {len(S['rows'])} niveaux × {len(S['cols'])} fonctions.", "info")

# ── Export / import ──
st.markdown("#### Enregistrer ou reprendre une grille")
x1, x2, x3 = st.columns(3)
csv = pd.DataFrame(S["cells"], columns=uc, index=labels_r).to_csv(sep=";").encode("utf-8-sig")
x1.download_button("Télécharger pour Excel (CSV)", csv, "grille_grai.csv", "text/csv",
                   icon=":material/table:", width="stretch")
x2.download_button("Télécharger la grille (JSON)", json.dumps(S, ensure_ascii=False, indent=1).encode("utf-8"),
                   "grille_grai.json", "application/json", icon=":material/download:", width="stretch")
up = x3.file_uploader("Reprendre une grille (JSON)", type=["json"], key=f"{K}_up", label_visibility="collapsed")
if up is not None and st.session_state.get(K + "_upname") != (up.name, up.size):
    try:
        d = json.load(io.TextIOWrapper(up, encoding="utf-8"))
        cols = [dict(Nom=str(c.get("Nom", "")), Code=str(c.get("Code", "")), Info=bool(c.get("Info"))) for c in d["cols"]]
        rows = [dict(H=str(r.get("H", "")), P=str(r.get("P", "")), Repère=str(r.get("Repère", ""))) for r in d["rows"]]
        cells = [[str(d["cells"][i][j]) if i < len(d["cells"]) and j < len(d["cells"][i]) else ""
                  for j in range(len(cols))] for i in range(len(rows))]
        st.session_state[K + "_attente"] = dict(cols=cols, rows=rows, cells=cells)
        st.session_state[K + "_upname"] = (up.name, up.size)
        st.rerun()
    except Exception:  # noqa: BLE001
        st.error("Fichier non reconnu : utilisez un JSON téléchargé depuis cette page.")

method("""
- **Colonnes** : les fonctions du système (acheter, approvisionner, planifier, gérer les ressources, livrer…),
  encadrées par les colonnes d'informations externes et internes.
- **Lignes** : les niveaux de décision, du stratégique (horizon long, période longue) au temps réel.
  Une décision prise au niveau (H, P) engage l'entreprise sur l'horizon H et est révisée toutes les périodes P.
- **Centre de décision** : intersection d'une fonction et d'un niveau où une décision est prise.
  Les cadres de décision (flèches doubles) relient les centres ; les flux d'information (flèches simples)
  se tracent à la main sur la grille exportée.
- La grille n'est pas conservée par le site : téléchargez-la (JSON) pour la reprendre plus tard.
""", "Rappels sur la grille GRAI")
