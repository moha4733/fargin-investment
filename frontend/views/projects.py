from pathlib import Path

import streamlit as st

from frontend.views.inquiry import show_inquiry

ASSETS_DIR = Path(__file__).resolve().parents[1] / "assets"


def project_image_path(filsti: str) -> Path | None:
    relativ_sti = Path(filsti)
    sti = (ASSETS_DIR / relativ_sti).resolve()
    if (
        relativ_sti.is_absolute()
        or not sti.is_relative_to(ASSETS_DIR)
        or not sti.is_file()
    ):
        return None
    return sti


def show_projects(projects):
    st.header("Åbne projekter")

    if not projects:
        st.info("Der er ingen åbne projekter.")
        return

    st.html(
        """<style>
        .st-key-project-grid [data-testid="stImage"] img {
            width: 100%;
            aspect-ratio: 16 / 9;
            object-fit: cover;
            border-radius: 0.35rem;
        }
        </style>"""
    )
    # Kortene ombrydes automatisk, når der ikke er plads til flere på en række.
    with st.container(
        horizontal=True,
        gap="small",
        vertical_alignment="distribute",
        key="project-grid",
    ):
        for project in projects:
            project_id = project["project_id"]
            with st.container(border=True, width=216, gap="xsmall"):
                filsti = project.get("forsidebillede")
                if filsti and (forside := project_image_path(filsti)):
                    st.image(str(forside), width="stretch")
                st.markdown(f"**{project['title']}**")
                st.caption(project["beliggenhed"])

                minimum_kr = project["minimum_ore"] / 100
                minimum_tekst = f"{minimum_kr:,.0f}".replace(",", ".")
                st.markdown(f"Min. **{minimum_tekst} kr.**")

                ledige = project["ledige_pladser"]
                i_alt = project["pladser_i_alt"]
                st.write(f"{ledige} af {i_alt} ledige pladser")

                if st.button("Se projekt", key=f"se-projekt-{project_id}"):
                    st.session_state["valgt_projekt_id"] = project_id
                    st.rerun()


def show_project_details(project):
    st.header(project["title"])
    st.write(f"Beliggenhed: {project['beliggenhed']}")
    st.write(project["beskrivelse"])
    st.write(f"Løbetid: {project['loebetid_maaneder']} måneder")

    # Formularen gælder det projekt, brugeren har åbnet.
    show_inquiry(project["project_id"])

    billeder = project.get("billeder", [])
    if billeder:
        st.subheader("Projektbilleder")
        for billede in billeder:
            sti = project_image_path(billede["filsti"])
            if sti is None:
                st.caption(f"Billedet kunne ikke vises: {billede['alt_tekst']}")
                continue
            st.image(str(sti), caption=billede["alt_tekst"], width="stretch")
