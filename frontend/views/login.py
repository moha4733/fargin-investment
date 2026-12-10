import httpx
import streamlit as st

from frontend.api_client import get_current_user, login, logout


def show_login() -> None:
    # Hver Streamlit-session får sin egen klient og sine egne cookies.
    if "api_client" not in st.session_state:
        st.session_state.api_client = httpx.Client()

    client = st.session_state.api_client
    # Kontrollér login hos Flask ved hver kørsel, hvis klienten har en cookie.
    # Gamle profiloplysninger må ikke alene afgøre, om vi er logget ind.
    st.session_state.pop("user", None)
    if client.cookies:
        try:
            result = get_current_user(client)
            user = result.get("user")
            if not isinstance(user, dict) or not isinstance(user.get("navn"), str):
                raise TypeError("Uventet svar")
            st.session_state.user = user
        except httpx.HTTPStatusError as error:
            if error.response.status_code == 401:
                client.cookies.clear()
                st.info("Din session er udløbet. Log ind igen.")
            else:
                st.error("Kunne ikke kontrollere loginstatus. Prøv igen.")
                if st.button("Prøv igen", key="retry_auth"):
                    st.rerun()
                return
        except (httpx.RequestError, ValueError, TypeError, AttributeError):
            st.error("Kunne ikke kontrollere loginstatus. Kontrollér forbindelsen.")
            if st.button("Prøv igen", key="retry_connection"):
                st.rerun()
            return

    if "user" in st.session_state:
        st.success(f"Du er logget ind som {st.session_state.user['navn']}.")
        if st.button("Log ud"):
            try:
                logout(client)
            except httpx.HTTPError:
                st.error("Kunne ikke logge ud. Kontrollér forbindelsen og prøv igen.")
            else:
                # Ryd både cookies og profil, og vis loginformularen igen.
                client.cookies.clear()
                st.session_state.pop("user", None)
                st.session_state.logout_message = True
                st.rerun()
        return

    if st.session_state.pop("logout_message", False):
        st.success("Du er logget ud.")

    st.subheader("Log ind")
    # Formularen sender først input, når brugeren trykker på knappen.
    # Felterne ryddes bagefter, så passwordet ikke bliver stående.
    with st.form("login_form", clear_on_submit=True):
        email = st.text_input("E-mail")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Log ind")

    if submitted:
        # Fjern gamle loginoplysninger før et nyt forsøg.
        st.session_state.pop("user", None)
        client = st.session_state.api_client
        client.cookies.clear()
        if not email.strip() or not password.strip():
            st.error("Udfyld både e-mail og password.")
        else:
            try:
                result = login(client, email, password)
                user = result.get("user")
                if not isinstance(user, dict) or not isinstance(user.get("navn"), str):
                    raise TypeError("Uventet svar")
                # Gem kun profiloplysninger, aldrig passwordet.
                st.session_state.user = user
                # Genkør siden, så /me bekræfter login og logout-knappen vises.
                st.rerun()
            except httpx.HTTPStatusError as error:
                if error.response.status_code == 401:
                    st.error("Forkert e-mail eller password.")
                elif error.response.status_code == 400:
                    st.error("Kontrollér dine loginoplysninger.")
                else:
                    st.error("Login mislykkedes på serveren. Prøv igen senere.")
            except httpx.RequestError:
                st.error("Kan ikke kontakte backenden. Kontrollér, at Flask kører.")
            except (ValueError, TypeError, AttributeError):
                st.error("Backenden returnerede et uventet svar.")
