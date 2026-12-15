import streamlit as st

from lib.ui import link, header, box

header("Factory Physics · Évaluation de performance",
       "Plateforme pédagogique ISAE-Supméca du module EVAL : modéliser et évaluer les performances des systèmes "
       "de production et des chaînes logistiques. Aucun logiciel à installer.")

P = "pages/"
SECTIONS = [
    ("G", "Pilotage · GRAI", "Décrire le système de décision.", [
        ("Grille GRAI", P + "10_pilotage/01_grille_grai.py"),
    ]),
    ("F", "Factory Physics", "Lois de base d'une ligne de production.", [
        ("Loi de Little et courbes de référence", P + "20_factory_physics/01_loi_de_little.py"),
        ("Ligne de production et goulot", P + "20_factory_physics/02_ligne_et_goulot.py"),
    ]),
    ("Q", "Files d'attente", "Attente, occupation, temps de séjour.", [
        ("File d'attente à un poste", P + "30_files_attente/01_file_simple.py"),
        ("Réseau de files (Jackson)", P + "30_files_attente/02_reseau_jackson.py"),
    ]),
    ("M", "Chaînes de Markov", "États d'une machine, disponibilité.", [
        ("Chaîne de Markov", P + "40_markov/01_chaine_markov.py"),
    ]),
    ("S", "Simulation", "Simuler pour vérifier les modèles.", [
        ("Simulation d'une ligne", P + "50_simulation/01_simulation_ligne.py"),
    ]),
    ("L", "Lean lab", "Confronter les mesures aux modèles.", [
        ("Relevés du lean lab et modèle", P + "60_lean_lab/01_releves_vs_modele.py"),
    ]),
]

cols = st.columns(3, gap="medium")
for i, (letter, name, desc, links) in enumerate(SECTIONS):
    with cols[i % 3].container(border=True):
        st.markdown(f"<span class='ss-letter'>{letter}</span> <b style='font-size:1.15rem'>{name}</b>",
                    unsafe_allow_html=True)
        st.caption(desc)
        for lab, page in links:
            link(page, label=lab, icon=":material/chevron_right:")

st.write("")
st.markdown("#### Parcours conseillé avec le lean lab")
st.markdown("""
1. **Décrire** le pilotage de l'atelier avec la grille GRAI (qui décide quoi, à quel horizon).
2. **Mesurer** sur une ligne : temps opératoires, en-cours, débit, temps de cycle.
3. **Modéliser** : goulot et courbes de référence, puis files d'attente et équation VUT ; disponibilité des postes
   par une chaîne de Markov.
4. **Vérifier** par simulation, puis **comparer** les relevés au modèle et proposer des améliorations.
""")
c1, c2 = st.columns(2)
with c1:
    box("<b>Vos propres données.</b> Chaque outil part d'un exemple inspiré du lean lab : remplacez les valeurs "
        "par vos mesures directement dans les tableaux. Rien n'est conservé par le site : téléchargez vos résultats.",
        "info")
with c2:
    box("<b>Modèles approchés.</b> Les formules supposent un régime stable. Vérifiez les hypothèses de chaque "
        "modèle avant de conclure sur un système réel.", "info")
