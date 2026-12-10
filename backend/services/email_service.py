import httpx
from flask import current_app


def send_email(recipient, subject, text, inquiry_id, recipient_type) -> str:
    # Indstillingerne kommer fra miljøet, aldrig fra frontend eller Git.
    api_key = current_app.config.get("RESEND_API_KEY")
    sender = current_app.config.get("RESEND_FROM_EMAIL")
    if not api_key or not sender or not recipient:
        current_app.logger.warning(
            "Mail ikke konfigureret: henvendelse=%s modtager=%s",
            inquiry_id,
            recipient_type,
        )
        return "not_configured"

    try:
        response = httpx.post(
            "https://api.resend.com/emails",
            headers={"Authorization": f"Bearer {api_key}"},
            json={"from": sender, "to": [recipient], "subject": subject, "text": text},
            timeout=httpx.Timeout(3.0, connect=2.0),
        )
        response.raise_for_status()
        # Et id betyder accepteret af Resend, ikke garanteret levering.
        result = response.json()
        if (
            not isinstance(result, dict)
            or not isinstance(result.get("id"), str)
            or not result["id"]
        ):
            raise ValueError("Resend svarede uden mail-id")
    except (httpx.HTTPError, ValueError):
        # Log kun reference og modtagertype, ikke nøgle, mailindhold eller persondata.
        current_app.logger.warning(
            "Mailforsøg fejlede: henvendelse=%s modtager=%s", inquiry_id, recipient_type
        )
        return "failed"
    return "accepted"


def send_inquiry_emails(inquiry_id, project_title, navn, email, telefon) -> dict:
    # De to mails forsøges hver for sig, også hvis den første fejler.
    investor_status = send_email(
        email,
        "Fargin Investment: Vi har modtaget din henvendelse",
        f"Hej {navn}\n\nTak for din interesse i {project_title}.\n"
        f"Din henvendelse har reference {inquiry_id}. Vi kontakter dig.\n\n"
        "Henvendelsen er uforpligtende og reserverer ikke en investorplads. "
        "Der er ikke gennemført en betaling. Alle projektdata er fiktive.\n\n"
        "Venlig hilsen\nFargin Investment",
        inquiry_id,
        "investor",
    )
    company_status = send_email(
        current_app.config.get("FARGIN_EMAIL"),
        f"Ny investorhenvendelse #{inquiry_id}",
        f"Ny henvendelse #{inquiry_id} om {project_title}.\n\n"
        f"Navn: {navn}\nE-mail: {email}\nTelefon: {telefon or 'Ikke oplyst'}\n\n"
        "Henvendelsen er gemt i databasen og kan følges op i adminpanelet. "
        "Ingen investorplads er reserveret.",
        inquiry_id,
        "fargin",
    )
    return {"investor": investor_status, "fargin": company_status}
