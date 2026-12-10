import httpx
import streamlit as st

from frontend.api_client import (
    get_admin_overview,
    update_inquiry_status,
    update_occupied_places,
)


def show_admin_error(error: httpx.HTTPError) -> None:
    # Der vises ikke gamle data, hvis adgangskontrollen eller requestet fejler.
    if isinstance(error, httpx.HTTPStatusError):
        status = error.response.status_code
        if status == 401:
            st.error("Din session er udløbet. Log ind igen.")
        elif status == 403:
            st.error("Kun administratorer har adgang.")
        elif status == 404:
            st.error("Henvendelsen eller projektet findes ikke længere.")
        elif status == 400:
            st.error("Kontrollér status eller antal pladser, og hent oversigten igen.")
        else:
            st.error("Serveren kunne ikke gennemføre handlingen.")
    else:
        st.error(
            "Forbindelsen fejlede. Hent oversigten igen for at se, om ændringen blev gemt."
        )


def show_admin() -> None:
    user = st.session_state.get("user")
    if user is None or user.get("rolle") != "admin":
        return
    client = st.session_state.api_client
    st.header("Administration")
    # Knappen genkører Streamlit, som henter friske data nedenfor.
    st.button("Opdatér adminoversigt", key="refresh_admin")
    try:
        overview = get_admin_overview(client)
    except httpx.HTTPError as error:
        show_admin_error(error)
        return
    except ValueError:
        st.error("Backenden returnerede et ugyldigt svar.")
        return

    if st.session_state.pop("admin_saved", False):
        st.success("Ændringen er gemt.")
    st.subheader("Investorhenvendelser")
    if not overview["inquiries"]:
        st.info("Der er endnu ingen henvendelser.")
    for inquiry in overview["inquiries"]:
        inquiry_id = inquiry["henvendelse_id"]
        with st.container(border=True):
            st.write(f"{inquiry['navn']} — {inquiry['titel']}")
            st.text(
                f"E-mail: {inquiry['email']}\nTelefon: {inquiry['telefon'] or 'Ikke oplyst'}"
            )
            st.caption(
                f"Oprettet: {inquiry['oprettet_dato']} · Status: {inquiry['status']}"
            )
            statuses = ["ny", "kontaktet", "afsluttet"]
            # Status i nøglen opdaterer feltet, når databaseværdien ændres.
            with st.form(f"status_form_{inquiry_id}"):
                status = st.selectbox(
                    "Opfølgningsstatus",
                    statuses,
                    index=statuses.index(inquiry["status"]),
                    key=f"status_{inquiry_id}_{inquiry['status']}",
                )
                save = st.form_submit_button("Gem status")
            if save:
                try:
                    update_inquiry_status(client, inquiry_id, status)
                except httpx.HTTPError as error:
                    show_admin_error(error)
                else:
                    st.session_state.admin_saved = True
                    st.rerun()

    st.subheader("Investorpladser")
    st.caption(
        "Opdatér først pladsantallet efter godkendelse af en investor. "
        "Opfølgningsstatus ændrer ikke pladserne automatisk."
    )
    if not overview["projects"]:
        st.info("Der er endnu ingen projekter.")
    for project in overview["projects"]:
        project_id = project["projekt_id"]
        with st.container(border=True):
            st.write(project["titel"])
            total, occupied = project["pladser_i_alt"], project["optagede_pladser"]
            st.write(f"{total - occupied} af {total} pladser er ledige.")
            with st.form(f"places_form_{project_id}"):
                value = st.number_input(
                    "Optagede pladser",
                    min_value=0,
                    max_value=total,
                    value=occupied,
                    step=1,
                    key=f"places_{project_id}_{occupied}_{total}",
                )
                save = st.form_submit_button("Gem pladser")
            if save:
                try:
                    update_occupied_places(client, project_id, value)
                except httpx.HTTPError as error:
                    show_admin_error(error)
                else:
                    st.session_state.admin_saved = True
                    st.rerun()
