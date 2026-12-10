class Project:
    project_id: int
    title: str
    beliggenhed: str
    beskrivelse: str
    minimum_ore: int
    lobetid_maaneder: int
    pladser_i_alt: int
    optagede_pladser: int
    afkastscenarie: str
    ricisi: str
    salgvilkaar: str
    status: str

    # Samler værdierne fra én projektrække i et Project-objekt.
    def __init__(
        self,
        project_id: int,
        title: str,
        beliggenhed: str,
        beskrivelse: str,
        minimum_ore: int,
        lobetid_maaneder: int,
        pladser_i_alt: int,
        optagede_pladser: int,
        afkastscenarie: str,
        ricisi: str,
        salgvilkaar: str,
        status: str,
    ):
        self.project_id = project_id
        self.title = title
        self.beliggenhed = beliggenhed
        self.beskrivelse = beskrivelse
        self.minimum_ore = minimum_ore
        self.lobetid_maaneder = lobetid_maaneder
        self.pladser_i_alt = pladser_i_alt
        self.optagede_pladser = optagede_pladser
        self.afkastscenarie = afkastscenarie
        self.ricisi = ricisi
        self.salgvilkaar = salgvilkaar
        self.status = status
