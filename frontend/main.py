import httpx
import streamlit as st

from frontend.api_client import get_health, get_projects
from frontend.views.projects import show_project_details, show_projects

st.set_page_config(page_title="Fargin Investment")
st.title("Fargin Investment")
st.write("Vi tester forbindelsen til backenden.")

if st.button("Test forbindelse"):
    try:
        health = get_health()
        if health == {"status": "ok"}:
            st.success("Forbindelsen til backenden virker.")
        else:
            st.error("Backenden returnerede et uventet svar.")
    except httpx.HTTPStatusError:
        st.error("Backenden returnerede en HTTP-fejl.")
    except httpx.RequestError:
        st.error(
            "Kan ikke kontakte backenden. Kontrollér, at Flask kører på port 5001."
        )
    except ValueError:
        st.error("Backenden returnerede et ugyldigt JSON-svar.")

client = st.session_state.get("api_client")

if client is None:
    st.info("Log ind for at se åbne projekter.")
else:
    try:
        projects = get_projects(client)
    except httpx.HTTPStatusError as exc:
        if exc.response.status_code == 401:
            st.warning("Log ind igen for at se projekterne.")
        else:
            st.error("Projekterne kunne ikke hentes.")
    except httpx.RequestError:
        st.error("Kan ikke kontakte backenden. Kontrollér, at Flask kører.")
    except ValueError:
        st.error("Backenden returnerede et ugyldigt JSON-svar.")
    else:
        valgt_id = st.session_state.get("valgt_projekt_id")
        valgt_projekt = None

        for project in projects:
            if project["project_id"] == valgt_id:
                valgt_projekt = project
                break

        if valgt_projekt is None:
            show_projects(projects)
        else:
            show_project_details(valgt_projekt)
