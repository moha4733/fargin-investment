from html import escape
from pathlib import Path

import streamlit as st

from frontend.views.inquiry import show_inquiry

ASSETS_DIR = Path(__file__).resolve().parents[1] / "assets"
KORT_PR_RAEKKE = 3

# Fælles udtryk for projektkort og detaljeside: lyse kort, serif-overskrifter
# og guldbrune detaljer.
PROJECT_STYLE = """<style>
.st-key-project-grid [class*="st-key-project-card-"] {
    background: #fffaf4;
    border: 1px solid #eadfd2;
    border-radius: 18px;
    overflow: hidden;
    padding: 0 0 1.4rem 0;
    gap: 0;
    height: 100%;
    transition: box-shadow 0.2s ease, transform 0.2s ease;
}
.st-key-project-grid [class*="st-key-project-card-"]:hover {
    box-shadow: 0 14px 34px rgba(60, 40, 20, 0.12);
    transform: translateY(-2px);
}
.st-key-project-grid [data-testid="stImage"] img {
    width: 100%;
    aspect-ratio: 16 / 9;
    object-fit: cover;
    border-radius: 0;
}
.fi-card-body { padding: 1.3rem 1.6rem 0 1.6rem; }
.fi-card-head {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 0.75rem;
}
.fi-card-title {
    font-family: Georgia, "Times New Roman", serif;
    font-size: 1.35rem;
    line-height: 1.3;
    color: #1f2a28;
    margin: 0;
}
.fi-chip {
    flex-shrink: 0;
    border: 1px solid #eadfd2;
    border-radius: 999px;
    padding: 0.15rem 0.7rem;
    font-size: 0.78rem;
    font-weight: 600;
    color: #5b4a3a;
    background: #fff;
    white-space: nowrap;
}
.fi-kicker { color: #6b625a; font-size: 0.9rem; margin-top: 0.3rem; }
.fi-rule { border: 0; border-top: 1px solid #eadfd2; margin: 1.1rem 0; }
.fi-big {
    font-family: Georgia, "Times New Roman", serif;
    font-size: 2.6rem;
    line-height: 1;
    color: #8a6a4b;
}
.fi-big-label { color: #4a423c; font-size: 0.92rem; margin-top: 0.25rem; }
.fi-facts {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 1rem;
}
.fi-fact-label {
    font-size: 0.72rem;
    line-height: 1.5;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: #6b625a;
}
.fi-fact-value { font-weight: 700; color: #1f2a28; margin-top: 0.25rem; }
.fi-fact-value.fi-accent { color: #2f7a4e; }
.fi-card-text {
    color: #4a423c;
    font-size: 0.93rem;
    line-height: 1.6;
    margin: 1.1rem 0 1.2rem 0;
}
/* Lige høje kort med knappen i bunden. */
.st-key-project-grid [data-testid="stColumn"] > div { height: 100%; }
.st-key-project-grid [data-testid="stColumn"] > div > [data-testid="stLayoutWrapper"] {
    flex: 1;
}
.st-key-project-grid [data-testid="stElementContainer"]:has(.stButton) {
    margin-top: auto;
    padding: 0 1.6rem;
}
.st-key-project-grid .stButton button {
    width: 100%;
    border-radius: 999px;
    border: 1px solid #eadfd2;
    background: #fff;
    color: #1f2a28;
    font-weight: 700;
    padding: 0.7rem 1rem;
}
.st-key-project-grid .stButton button:hover {
    border-color: #8a6a4b;
    color: #8a6a4b;
}

/* Detaljeside */
.fi-detail-title {
    font-family: Georgia, "Times New Roman", serif;
    font-size: 2.6rem;
    line-height: 1.15;
    color: #e6d5c1;
    margin: 0.6rem 0 0.5rem 0;
}
.fi-lead,
.fi-lead p { color: #d9d0c4; font-size: 1.15rem !important; line-height: 1.65; }
.fi-detail-facts {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
    gap: 1rem;
    background: rgba(255, 255, 255, 0.04);
    border: 1px solid rgba(230, 213, 193, 0.18);
    border-radius: 18px;
    padding: 1.2rem 1.4rem;
    margin: 1.4rem 0;
}
.fi-section-title {
    font-family: Georgia, "Times New Roman", serif;
    font-size: 1.4rem;
    color: #e6d5c1;
    margin: 1.6rem 0 0.5rem 0;
}
.fi-section-text { color: #d9d0c4; line-height: 1.65; }
.fi-detail-facts .fi-fact-label { color: #a9b5ae; }
.fi-detail-facts .fi-fact-value { color: #efe6da; }
.fi-detail-facts .fi-fact-value.fi-accent { color: #8fd3a8; }
.st-key-project-gallery [data-testid="stImage"] img {
    border-radius: 14px;
    object-fit: cover;
}
/* Formularen bliver stående i højre side, mens man scroller i projektet. */
.st-key-project-detail [data-testid="stColumn"] > div { height: 100%; }
.st-key-project-detail [data-testid="stLayoutWrapper"]:has(> .st-key-inquiry-panel) {
    position: sticky;
    top: 4.5rem;
}
.st-key-inquiry-panel {
    background: rgba(255, 255, 255, 0.04);
    border: 1px solid rgba(230, 213, 193, 0.18);
    border-radius: 18px;
    padding: 1.6rem 1.6rem 1.2rem 1.6rem;
}
.st-key-inquiry-panel [data-testid="stFormSubmitButton"] button {
    width: 100%;
    border-radius: 999px;
    border: 0;
    background: linear-gradient(90deg, #cdb89f, #9c7a5b);
    color: #1f2a28;
    font-weight: 700;
    padding: 0.7rem 1rem;
}
.st-key-inquiry-panel [data-testid="stForm"] { border: 0; padding: 0; }

/* Slogan over projektoversigten */
.fi-hero { padding: 2.5rem 0 3rem 0; max-width: 46rem; }
.fi-pill {
    display: inline-flex;
    align-items: center;
    gap: 0.5rem;
    border: 1px solid rgba(230, 213, 193, 0.25);
    border-radius: 999px;
    padding: 0.35rem 0.9rem;
    font-size: 0.75rem;
    font-weight: 700;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: #d9cbb9;
}
.fi-pill::before {
    content: "";
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: #c9ad8d;
}
.fi-hero-title {
    font-family: Georgia, "Times New Roman", serif;
    font-size: clamp(2.4rem, 5vw, 3.8rem);
    line-height: 1.08;
    color: #e6d5c1;
    margin: 1.3rem 0 1.2rem 0;
}
.fi-hero-title em { color: #b89a78; }
.fi-hero-text,
.fi-hero-text p {
    color: #d9d0c4;
    font-size: 1.25rem !important;
    line-height: 1.6;
}
.fi-list-title {
    font-family: Georgia, "Times New Roman", serif;
    font-size: 1.8rem;
    color: #e6d5c1;
    border-top: 1px solid rgba(230, 213, 193, 0.18);
    padding-top: 2rem;
}
</style>"""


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


def html_block(markup: str) -> None:
    # Fjern indrykning, så Markdown ikke læser HTML'en som en kodeblok.
    linjer = (linje.strip() for linje in markup.splitlines())
    st.markdown("\n".join(linje for linje in linjer if linje), unsafe_allow_html=True)


def format_kr(ore: int) -> str:
    return f"{ore / 100:,.0f}".replace(",", ".") + " kr."


def format_procent(promille: int) -> str:
    # 42 promille vises som 4,2 %.
    return f"{promille / 10:.1f}".replace(".", ",") + " %"


def udbetaling_kr(project) -> str:
    # Forventet udbetaling om året ved minimumsinvesteringen.
    ore = project["minimum_ore"] * project["forventet_afkast_promille"] // 1000
    return f"{ore / 100:,.0f}".replace(",", ".") + " kr/år"


def kort_tekst(tekst: str, maks: int = 150) -> str:
    if len(tekst) <= maks:
        return tekst
    return tekst[:maks].rsplit(" ", 1)[0] + " …"


def show_slogan() -> None:
    html_block(
        """<div class="fi-hero">
        <span class="fi-pill">Fargin Investment</span>
        <div class="fi-hero-title">Boliginvesteringer i Danmark,
        <em>uden</em> selv at gøre arbejdet.</div>
        <div class="fi-hero-text">Du ejer boligerne 100 % selv. Vi finder dem,
        skaffer finansieringen, bygger eller lejer ud og driver dem bagefter.</div>
        </div>"""
    )


def show_projects(projects):
    st.html(PROJECT_STYLE)
    show_slogan()
    st.header("Åbne projekter")
    st.caption(
        "Udvalgte ejendomsprojekter, der er åbne for investorer. "
        "Tryk på et projekt for at se det hele."
    )

    if not projects:
        st.info("Der er ingen åbne projekter.")
        return

    with st.container(key="project-grid"):
        for start in range(0, len(projects), KORT_PR_RAEKKE):
            raekke = projects[start : start + KORT_PR_RAEKKE]
            kolonner = st.columns(KORT_PR_RAEKKE, gap="medium")
            for kolonne, project in zip(kolonner, raekke):
                with kolonne:
                    show_project_card(project)


def show_project_card(project) -> None:
    project_id = project["project_id"]
    with st.container(key=f"project-card-{project_id}"):
        filsti = project.get("forsidebillede")
        if filsti and (forside := project_image_path(filsti)):
            st.image(str(forside), width="stretch")

        ledige = project["ledige_pladser"]
        i_alt = project["pladser_i_alt"]
        beskrivelse = project.get("beskrivelse") or ""

        html_block(
            f"""<div class="fi-card-body">
              <div class="fi-card-head">
                <div class="fi-card-title">{escape(project["title"])}</div>
                <span class="fi-chip">{escape(project["beliggenhed"])}</span>
              </div>
              <div class="fi-kicker">{ledige} af {i_alt} ledige pladser</div>
              <hr class="fi-rule">
              <div class="fi-big">{format_procent(project["forventet_afkast_promille"])}</div>
              <div class="fi-big-label">forventet afkast om året</div>
              <hr class="fi-rule">
              <div class="fi-facts">
                <div>
                  <div class="fi-fact-label">Minimum investering</div>
                  <div class="fi-fact-value">{format_kr(project["minimum_ore"])}</div>
                </div>
                <div>
                  <div class="fi-fact-label">Forventet udbetaling om året</div>
                  <div class="fi-fact-value fi-accent">{udbetaling_kr(project)}</div>
                </div>
              </div>
              <div class="fi-card-text">{escape(kort_tekst(beskrivelse))}</div>
            </div>"""
        )

        if st.button("Se projekt  →", key=f"se-projekt-{project_id}", width="stretch"):
            st.session_state["valgt_projekt_id"] = project_id
            st.rerun()


def show_project_details(project):
    st.html(PROJECT_STYLE)
    with st.container(key="project-detail"):
        show_project_columns(project)


def show_project_columns(project) -> None:
    venstre, hoejre = st.columns([3, 2], gap="large")

    # Projektets indhold til venstre, henvendelsen til højre.
    with venstre:
        html_block(
            f"""<span class="fi-chip">{escape(project["beliggenhed"])}</span>
            <div class="fi-detail-title">{escape(project["title"])}</div>
            <div class="fi-lead">{escape(project["beskrivelse"])}</div>
            <div class="fi-detail-facts">
              <div>
                <div class="fi-fact-label">Minimum investering</div>
                <div class="fi-fact-value">{format_kr(project["minimum_ore"])}</div>
              </div>
              <div>
                <div class="fi-fact-label">Forventet afkast</div>
                <div class="fi-fact-value">
                  {format_procent(project["forventet_afkast_promille"])} om året
                </div>
              </div>
              <div>
                <div class="fi-fact-label">Udbetaling om året</div>
                <div class="fi-fact-value fi-accent">{udbetaling_kr(project)}</div>
              </div>
              <div>
                <div class="fi-fact-label">Ledige pladser</div>
                <div class="fi-fact-value fi-accent">
                  {project["ledige_pladser"]} af {project["pladser_i_alt"]}
                </div>
              </div>
            </div>"""
        )

        show_project_images(project.get("billeder", []))

        for overskrift, felt in (
            ("Afkastscenarie", "afkastscenarie"),
            ("Risici", "risici"),
            ("Salgsvilkår", "salgsvilkaar"),
        ):
            if tekst := project.get(felt):
                html_block(
                    f'<div class="fi-section-title">{overskrift}</div>'
                    f'<div class="fi-section-text">{escape(tekst)}</div>'
                )

    with hoejre:
        user = st.session_state.get("user") or {}
        if user.get("rolle") == "admin":
            # Administratorer sender ikke henvendelser og ser derfor ingen formular.
            st.info("Henvendelser til projektet følges op i administrationen.")
            return
        with st.container(key="inquiry-panel"):
            # Formularen gælder det projekt, brugeren har åbnet.
            show_inquiry(project["project_id"])


def show_project_images(billeder) -> None:
    if not billeder:
        return

    html_block('<div class="fi-section-title">Projektbilleder</div>')
    with st.container(key="project-gallery"):
        foerste, *resten = billeder
        show_project_image(foerste)
        for start in range(0, len(resten), 2):
            kolonner = st.columns(2, gap="small")
            for kolonne, billede in zip(kolonner, resten[start : start + 2]):
                with kolonne:
                    show_project_image(billede)


def show_project_image(billede) -> None:
    sti = project_image_path(billede["filsti"])
    if sti is None:
        st.caption(f"Billedet kunne ikke vises: {billede['alt_tekst']}")
        return
    st.image(str(sti), caption=billede["alt_tekst"], width="stretch")
