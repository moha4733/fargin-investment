import httpx
import streamlit as st

from frontend.api_client import get_health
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

example_projects = [
    {
        "project_id": 1,
        "title": "Ejendomsprojekt i Hvidovre",
        "beliggenhed": "Hvidovre",
        "minimum_ore": 25000000,
        "pladser_i_alt": 8,
        "ledige_pladser": 3,
    }
]

# Find projektet med det ID, som knappen "Se projekt" gemte.
valgt_id = st.session_state.get("valgt_projekt_id")
valgt_projekt = None

for project in example_projects:
    if project["project_id"] == valgt_id:
        valgt_projekt = project
        break

# Vis oversigten, når der ikke er valgt et projekt.
if valgt_projekt is None:
    show_projects(example_projects)
else:
    show_project_details(valgt_projekt)