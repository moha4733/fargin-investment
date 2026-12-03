class User:
    navn: str
    email: str
    password_hash: str
    telefon: str | None
    rolle: str
    bruger_id: int | None

    def __init__(
        self, navn, email, password_hash, telefon=None, rolle="investor", bruger_id=None
    ):
        self.navn = navn
        self.email = email
        self.password_hash = password_hash
        self.telefon = telefon
        self.rolle = rolle
        self.bruger_id = bruger_id
