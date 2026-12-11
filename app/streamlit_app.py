"""Page de test de la recherche (livrable 2). Appelle l'API FastAPI : aucun accès direct aux index.

Lancement :  streamlit run app/streamlit_app.py   (l'API doit tourner : uvicorn src.api:app --port 8000)
"""
from __future__ import annotations

import os

import requests
import streamlit as st
import yaml

API = os.environ.get("MAINTIDOC_API", "http://localhost:8000")
RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

st.set_page_config(page_title="MaintiDoc - recherche", layout="wide")
users = yaml.safe_load(open(os.path.join(RACINE, "config", "utilisateurs.yaml"), encoding="utf-8"))["utilisateurs"]

st.title("MaintiDoc · recherche multimodale")
st.caption("Livrable 2 : ingestion, recherche texte et image, contrôle d'accès. "
           "Aucune réponse générée à ce stade : la liste des éléments sources est affichée.")

with st.sidebar:
    utilisateur = st.selectbox("Utilisateur (fictif)", list(users),
                               format_func=lambda u: f"{u} · {', '.join(users[u]['groupes'])}")
    config = st.radio("Configuration", ["texte_image", "texte", "texte_image_egal"],
                      format_func=lambda c: {"texte": "Texte seul", "texte_image": "Texte + images (RRF pondérée)",
                                             "texte_image_egal": "Texte + images (RRF poids égaux)"}[c])
    top = st.slider("Nombre de résultats", 3, 10, 5)
    st.divider()
    st.markdown("**Ouvrir une page** (contrôle d'accès à l'affichage)")
    doc_page = st.text_input("document_id", placeholder="manuel_cta01")
    num_page = st.number_input("page", 1, 50, 1)
    ouvrir = st.button("Ouvrir la page")

h = {"X-Utilisateur": utilisateur}

if ouvrir and doc_page:
    r = requests.get(f"{API}/documents/{doc_page}/pages/{int(num_page)}", headers=h, timeout=30)
    if r.status_code == 200:
        st.image(r.content, caption=f"{doc_page} p.{int(num_page)}", width=520)
    else:
        st.error(f"⛔ {r.status_code} · {r.json().get('detail')}  (utilisateur {utilisateur})")

with st.form("recherche"):
    c1, c2 = st.columns([3, 2])
    question = c1.text_area("Question", placeholder="Que signifie l'alarme HA ?", height=90)
    photo = c2.file_uploader("Photo (facultative)", type=["png", "jpg", "jpeg"])
    lancer = st.form_submit_button("Rechercher", type="primary")

if lancer:
    files = {"photo": (photo.name, photo.getvalue(), photo.type)} if photo else None
    r = requests.post(f"{API}/search", data={"question": question, "config": config, "top": top},
                      files=files, headers=h, timeout=120)
    if r.status_code != 200:
        st.error(f"{r.status_code} · {r.json().get('detail')}")
    else:
        rep = r.json()
        st.markdown(f"**{len(rep['resultats'])} résultats** pour `{utilisateur}` "
                    f"(groupes : {', '.join(rep['groupes'])}) · configuration `{rep['config']}` · {rep['duree_ms']} ms")
        if photo:
            st.image(photo, caption="Photo jointe", width=220)
        for x in rep["resultats"]:
            with st.container(border=True):
                a, b = st.columns([1, 4])
                img = requests.get(API + x["miniature"], headers=h, timeout=30)
                if img.status_code == 200:
                    a.image(img.content, width=170)
                b.markdown(f"**{x['rang']}. {x['document_id']}** · p.{x['page']} · `{x['element_id']}` · "
                           f"{x['type_element']} · score RRF {x['score_rrf']:.4f}")
                b.caption(f"{x['titre_document']} ({x['version']}) · listes : {x['sources']}")
                b.write(x["extrait"])
