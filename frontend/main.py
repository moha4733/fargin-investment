import httpx
import streamlit as st

from frontend.api_client import get_project, get_projects
from frontend.views.admin import show_admin
from frontend.views.login import refresh_session, show_account, show_login
from frontend.views.projects import show_project_details, show_projects
from frontend.views.register import show_register

st.set_page_config(page_title="Fargin Investment", layout="wide")

# Bekræft sessionen, før vi vælger indhold efter brugerens rolle.
session_ok = refresh_session()
title_column, account_column = st.columns([4, 1])
with title_column:
    st.title("Fargin Investment")
with account_column:
    if "user" in st.session_state:
        # Placér kontoinfo og Log ud helt ude til højre.
        with st.container(horizontal_alignment="right"):
            show_account()

if not session_ok:
    st.stop()

user = st.session_state.get("user")
if user is None:
    # Registrering er kun relevant, når man ikke allerede er logget ind.
    login_tab, register_tab = st.tabs(["Log ind", "Opret bruger"])
    with login_tab:
        show_login()
    with register_tab:
        show_register()
    st.session_state.pop("valgt_projekt_id", None)
    st.stop()

if user.get("rolle") == "admin":
    # Admin starter i administrationen og kan selv vælge projektoversigten.
    page = st.radio(
        "Visning",
        ["Administration", "Projekter"],
        horizontal=True,
        key="admin_navigation",
        label_visibility="collapsed",
    )
    if page == "Administration":
        show_admin()
        st.stop()

client = st.session_state.api_client
valgt_id = st.session_state.get("valgt_projekt_id")
# Vis tilbageknappen også, hvis detaljekaldet fejler.
if valgt_id is not None and st.button("Tilbage til projekter"):
    st.session_state.pop("valgt_projekt_id", None)
    st.rerun()

try:
    if valgt_id is None:
        show_projects(get_projects(client))
    else:
        show_project_details(get_project(client, valgt_id))
except httpx.HTTPStatusError as exc:
    if exc.response.status_code == 401:
        st.warning("Log ind igen for at se projekterne.")
    elif valgt_id is not None and exc.response.status_code == 404:
        st.error("Projektet er ikke længere tilgængeligt.")
    else:
        st.error("Projektdata kunne ikke hentes.")
except httpx.RequestError:
    st.error("Kan ikke kontakte backenden. Kontrollér, at Flask kører.")
except ValueError:
    st.error("Backenden returnerede et ugyldigt JSON-svar.")
