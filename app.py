from pathlib import Path
from flask import Flask, render_template, request
from openpyxl import load_workbook
from werkzeug.utils import secure_filename
from werkzeug.exceptions import RequestEntityTooLarge
import os

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024  # 20 MB
ALLOWED_EXTENSIONS = {".xlsx", ".xlsm"}

def format_value(value):
    if value is None:
        return ""
    return str(value)

@app.route("/", methods=["GET", "POST"])
def index():
    headers = None
    error = None
    filename = None
    sheet_name = None

    if request.method == "POST":
        uploaded = request.files.get("excel_file")
        if not uploaded or not uploaded.filename:
            error = "Sélectionnez un fichier Excel."
        else:
            filename = secure_filename(uploaded.filename)
            extension = Path(filename).suffix.lower()
            if extension not in ALLOWED_EXTENSIONS:
                error = "Format non pris en charge. Utilisez un fichier .xlsx ou .xlsm."
            else:
                try:
                    # Le fichier est lu directement depuis l'envoi : il n'est pas conservé sur le disque.
                    workbook = load_workbook(uploaded, read_only=True, data_only=True)
                    if not workbook.sheetnames:
                        error = "Le classeur ne contient aucune feuille."
                    else:
                        worksheet = workbook[workbook.sheetnames[0]]
                        sheet_name = worksheet.title
                        first_row = next(
                            worksheet.iter_rows(min_row=1, max_row=1, values_only=True),
                            ()
                        )
                        headers = [format_value(value) for value in first_row]
                        if not headers:
                            error = "La première feuille ne contient aucune cellule sur la première ligne."
                            headers = None
                    workbook.close()
                except Exception:
                    error = "Impossible de lire ce fichier. Vérifiez qu'il s'agit d'un fichier Excel valide et non protégé par mot de passe."

    return render_template(
        "index.html",
        headers=headers,
        error=error,
        filename=filename,
        sheet_name=sheet_name
    )

@app.errorhandler(RequestEntityTooLarge)
def file_too_large(_error):
    return render_template(
        "index.html",
        headers=None,
        error="Le fichier dépasse la limite de 20 Mo.",
        filename=None,
        sheet_name=None
    ), 413

if __name__ == "__main__":
    # Accessible uniquement depuis le PC local.
    app.run(host="127.0.0.1", port=5000, debug=False)
