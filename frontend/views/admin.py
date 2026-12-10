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
    # To adskilte bokse holder oversigten kort, også med mange projekter.
    places_column, inquiries_column = st.columns(2, gap="large")
    with places_column, st.container(border=True):
        show_places(overview["projects"], client)
    with inquiries_column, st.container(border=True):
        show_inquiries(overview["inquiries"], client)


def show_places(projects, client) -> None:
    st.subheader("Investorpladser")
    total = sum(p["pladser_i_alt"] for p in projects)
    occupied = sum(p["optagede_pladser"] for p in projects)
    all_column, occupied_column, free_column = st.columns(3)
    all_column.metric("Samlet", total)
    occupied_column.metric("Optagede", occupied)
    free_column.metric("Ledige", total - occupied)
    if not projects:
        st.info("Der er endnu ingen projekter.")
        return

    # Vis ét projekt ad gangen frem for en lang række redigeringsformularer.
    by_id = {p["projekt_id"]: p for p in projects}
    project_id = st.selectbox(
        "Vælg projekt",
        list(by_id),
        format_func=lambda value: by_id[value]["titel"],
        key="admin_project",
    )
    project = by_id[project_id]
    total, occupied = project["pladser_i_alt"], project["optagede_pladser"]
    st.caption(f"{total - occupied} af {total} pladser er ledige i projektet.")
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
    st.caption("Opdatér først efter godkendelse af en investor.")
    if save:
        try:
            update_occupied_places(client, project_id, value)
        except httpx.HTTPError as error:
            show_admin_error(error)
        else:
            st.session_state.admin_saved = True
            st.rerun()


def show_inquiries(inquiries, client) -> None:
    st.subheader("Investorhenvendelser")
    total_column, new_column = st.columns(2)
    total_column.metric("Samlet", len(inquiries))
    new_column.metric("Nye", sum(i["status"] == "ny" for i in inquiries))
    if not inquiries:
        st.info("Der er endnu ingen henvendelser.")
        return

    # Vælg en henvendelse; resten af boksen viser kun denne persons oplysninger.
    by_id = {i["henvendelse_id"]: i for i in inquiries}
    inquiry_id = st.selectbox(
        "Vælg henvendelse",
        list(by_id),
        format_func=lambda value: (
            f"#{value} · {by_id[value]['navn']} · {by_id[value]['titel']}"
        ),
        key="admin_inquiry",
    )
    inquiry = by_id[inquiry_id]
    st.text(
        f"E-mail: {inquiry['email']}\nTelefon: {inquiry['telefon'] or 'Ikke oplyst'}"
    )
    st.caption(f"Oprettet: {inquiry['oprettet_dato']}")
    statuses = ["ny", "kontaktet", "afsluttet"]
    with st.form(f"status_form_{inquiry_id}"):
        status = st.selectbox(
            "Opfølgningsstatus",
            statuses,
            index=statuses.index(inquiry["status"]),
            key=f"status_{inquiry_id}_{inquiry['status']}",
        )
        save = st.form_submit_button("Gem status")
    st.caption("Opfølgningsstatus ændrer ikke antallet af pladser.")
    if save:
        try:
            update_inquiry_status(client, inquiry_id, status)
        except httpx.HTTPError as error:
            show_admin_error(error)
        else:
            st.session_state.admin_saved = True
            st.rerun()
