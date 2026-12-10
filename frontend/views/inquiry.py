import httpx
import streamlit as st

from frontend.api_client import send_inquiry


def show_inquiry(project_id: int) -> None:
    user = st.session_state.get("user")
    client = st.session_state.get("api_client")
    if user is None or client is None:
        st.info("Log ind for at sende en henvendelse.")
        return

    # Administratorer følger op i adminpanelet og skal ikke udfylde formularen.
    if user.get("rolle") == "admin":
        return

    st.subheader("Bed om at blive kontaktet")
    st.write("Henvendelsen er uforpligtende og reserverer ikke en investorplads.")
    st.caption(
        "Kontaktoplysningerne opdaterer din profil. Ændrer du e-mail, "
        "skal du også bruge den nye e-mail ved login."
    )
    # Knyt felterne til både bruger og projekt, så kladder ikke blandes sammen.
    key = f"inquiry_{project_id}_{user['email']}"
    with st.form(key, clear_on_submit=True):
        navn = st.text_input("Navn", value=user["navn"], key=f"{key}_navn")
        email = st.text_input("E-mail", value=user["email"], key=f"{key}_email")
        telefon = st.text_input(
            "Telefonnummer (valgfrit)",
            value=user.get("telefon") or "",
            key=f"{key}_telefon",
        )
        submitted = st.form_submit_button("Send henvendelse", width="stretch")
    if submitted:
        try:
            # Backend validerer input og gemmer kontaktdata og henvendelse samlet.
            result = send_inquiry(
                client, project_id, navn, email, telefon.strip() or None
            )
            message = result.get("message")
            if not isinstance(message, str):
                raise TypeError("Uventet svar")
            st.success(message)
            # Gemningen er lykkedes, selv hvis kvitteringsmailen ikke kunne sendes.
            if result.get("email_status", {}).get("investor") != "accepted":
                st.warning(
                    "Din henvendelse er gemt, men vi kunne ikke bekræfte "
                    "afsendelsen af kvitteringsmailen. Du behøver ikke indsende igen."
                )
        except httpx.HTTPStatusError as error:
            status = error.response.status_code
            if status in (400, 404, 409):
                # Vis den korte valideringsbesked fra vores API.
                try:
                    message = error.response.json().get("error")
                except (ValueError, AttributeError):
                    message = None
                st.error(
                    message
                    if isinstance(message, str)
                    else "Henvendelsen kunne ikke sendes."
                )
            elif status == 401:
                st.session_state.pop("user", None)
                client.cookies.clear()
                st.error("Din session er udløbet. Log ind igen.")
            else:
                st.error("Henvendelsen kunne ikke sendes. Prøv igen senere.")
        except httpx.RequestError:
            st.error(
                "Kunne ikke bekræfte indsendelsen. Kontrollér forbindelsen. "
                "Prøv igen; samme henvendelse bliver ikke gemt to gange."
            )
        except (ValueError, TypeError, AttributeError):
            st.error("Backenden returnerede et uventet svar.")
