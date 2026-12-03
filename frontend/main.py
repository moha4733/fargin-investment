import httpx
import streamlit as st

from frontend.api_client import get_health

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
