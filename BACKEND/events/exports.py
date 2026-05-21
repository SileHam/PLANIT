from django.http import HttpResponse
from django.utils import timezone
from openpyxl import Workbook
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas


def export_participants_excel(evenement):
    """Genere un fichier Excel avec la liste des participants."""
    wb = Workbook()
    ws = wb.active
    ws.title = "Participants"
    ws.append(["Nom utilisateur", "Nom", "Email", "Telephone", "Statut", "Date inscription", "Notes"])

    for inscription in evenement.inscription_set.select_related("participant"):
        participant = inscription.participant
        ws.append(
            [
                participant.username,
                participant.get_full_name(),
                participant.email,
                participant.telephone,
                inscription.get_statut_display(),
                timezone.localtime(inscription.date_inscription).strftime("%Y-%m-%d %H:%M"),
                inscription.notes,
            ]
        )

    response = HttpResponse(
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    response["Content-Disposition"] = f'attachment; filename="participants-{evenement.pk}.xlsx"'
    wb.save(response)
    return response


def export_participants_pdf(evenement):
    """Genere un fichier PDF simple avec la liste des participants."""
    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = f'attachment; filename="participants-{evenement.pk}.pdf"'

    pdf = canvas.Canvas(response, pagesize=A4)
    _, hauteur = A4
    y = hauteur - 50

    pdf.setFont("Helvetica-Bold", 14)
    pdf.drawString(40, y, f"Participants - {evenement.titre}")
    y -= 30

    pdf.setFont("Helvetica-Bold", 9)
    colonnes = [40, 150, 290, 430]
    entetes = ["Utilisateur", "Nom", "Email", "Statut"]
    for x, entete in zip(colonnes, entetes):
        pdf.drawString(x, y, entete)
    y -= 18

    pdf.setFont("Helvetica", 8)
    for inscription in evenement.inscription_set.select_related("participant"):
        if y < 50:
            pdf.showPage()
            y = hauteur - 50
            pdf.setFont("Helvetica", 8)

        participant = inscription.participant
        valeurs = [
            participant.username,
            participant.get_full_name() or "-",
            participant.email or "-",
            inscription.get_statut_display(),
        ]
        for x, valeur in zip(colonnes, valeurs):
            pdf.drawString(x, y, str(valeur)[:24])
        y -= 16

    pdf.save()
    return response
