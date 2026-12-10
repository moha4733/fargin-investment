import httpx
import streamlit as st

from frontend.api_client import register


def show_register() -> None:
    st.subheader("Opret bruger")
    st.write("Udfyld dine oplysninger. Telefonnummer er valgfrit.")

    # Saml felterne i en formular, og ryd dem efter afsendelse.
    with st.form("register_form", clear_on_submit=True):
        navn = st.text_input("Navn", key="register_navn")
        email = st.text_input("E-mail", key="register_email")
        password = st.text_input(
            "Password", type="password", help="Mindst 8 tegn.", key="register_password"
        )
        telefon = st.text_input("Telefonnummer (valgfrit)", key="register_telefon")
        submitted = st.form_submit_button("Opret bruger")

    if submitted:
        # En hurtig kontrol i visningen; backend validerer også alle input.
        if not navn.strip() or not email.strip() or not password.strip():
            st.error("Udfyld navn, e-mail og password.")
        elif len(password) < 8:
            st.error("Password skal indeholde mindst 8 tegn.")
        else:
            try:
                # Et tomt telefonfelt sendes som None. Passwordet gemmes ikke her.
                result = register(navn, email, password, telefon.strip() or None)
                if not isinstance(result, dict) or not isinstance(
                    result.get("user"), dict
                ):
                    raise TypeError("Uventet svar")
                st.success(
                    "Din bruger er oprettet. Du kan nu logge ind under 'Log ind'."
                )
            except httpx.HTTPStatusError as error:
                if error.response.status_code == 409:
                    st.error("E-mailen er allerede registreret. Prøv at logge ind.")
                elif error.response.status_code == 400:
                    st.error("Kontrollér dine oplysninger og e-mailens format.")
                else:
                    st.error("Brugeren kunne ikke oprettes. Prøv igen senere.")
            except httpx.RequestError:
                st.error("Kan ikke kontakte backenden. Kontrollér, at Flask kører.")
            except (ValueError, TypeError):
                st.error("Backenden returnerede et uventet svar.")
