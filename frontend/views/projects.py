import streamlit as st

from frontend.views.inquiry import show_inquiry


def show_projects(projects):
    st.header("Åbne projekter")

    if not projects:
        st.info("Der er ingen åbne projekter.")
        return

    for project in projects:
        with st.container(border=True):
            st.subheader(project["title"])
            st.write(f"Beliggenhed: {project['beliggenhed']}")

            minimum_kr = project["minimum_ore"] / 100
            minimum_tekst = f"{minimum_kr:,.0f}".replace(",", ".")
            st.write(f"Minimumsinvestering: {minimum_tekst} kr.")

            ledige = project["ledige_pladser"]
            i_alt = project["pladser_i_alt"]
            st.write(f"{ledige} af {i_alt} ledige pladser")

            # Gem ID'et for det kort, brugeren klikker på.
            project_id = project["project_id"]
            if st.button("Se projekt", key=f"se-projekt-{project_id}"):
                st.session_state["valgt_projekt_id"] = project_id
                st.rerun()


def show_project_details(project):
    st.header(project["title"])
    st.write(f"Beliggenhed: {project['beliggenhed']}")

    # Fjern valget, så oversigten vises igen.
    if st.button("Tilbage til projekter"):
        st.session_state.pop("valgt_projekt_id", None)
        st.rerun()

    # Formularen gælder det projekt, brugeren har åbnet.
    show_inquiry(project["project_id"])
