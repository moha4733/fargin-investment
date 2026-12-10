import httpx
import streamlit as st

from frontend.api_client import get_health
from frontend.views.login import show_login
from frontend.views.register import show_register

# Angiv browserfanens titel og vis sidens overskrift og tekst.
st.set_page_config(page_title="Fargin Investment")
st.title("Fargin Investment")
# Hver fane viser sin egen formular fra views-mappen.
login_tab, register_tab = st.tabs(["Log ind", "Opret bruger"])
with login_tab:
    show_login()
with register_tab:
    show_register()

st.divider()
st.caption("Kontrollér forbindelsen til backenden")

# Koden i if-blokken kører, når brugeren trykker på knappen.
if st.button("Test forbindelse"):
    try:
        # Hent backendens status gennem vores API-klient.
        health = get_health()
        # Vis succes, hvis svaret har det forventede indhold.
        if health == {"status": "ok"}:
            st.success("Forbindelsen til backenden virker.")
        else:
            st.error("Backenden returnerede et uventet svar.")
    # Vis forståelige beskeder, hvis requestet eller svaret fejler.
    except httpx.HTTPStatusError:
        st.error("Backenden returnerede en HTTP-fejl.")
    except httpx.RequestError:
        # Fx hvis Flask er stoppet, eller requestet får timeout.
        st.error(
            "Kan ikke kontakte backenden. Kontrollér, at Flask kører på port 5001."
        )
    except ValueError:
        # Svaret kunne ikke læses som JSON.
        st.error("Backenden returnerede et ugyldigt JSON-svar.")
