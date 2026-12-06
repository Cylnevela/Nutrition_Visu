from pathlib import Path
from numbers import Real
from flask import Flask, render_template, request, jsonify
from openpyxl import load_workbook
from werkzeug.utils import secure_filename
from werkzeug.exceptions import RequestEntityTooLarge
import os

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024  # 20 MB
ALLOWED_EXTENSIONS = {".xlsx", ".xlsm"}
latest_radar_data = None
latest_filename = None
latest_sheet_name = None

def format_value(value):
    if value is None:
        return ""
    return str(value)

def extract_radar_data(uploaded_file):
    workbook = load_workbook(uploaded_file, read_only=True, data_only=True)
    try:
        if not workbook.sheetnames:
            raise ValueError("Le classeur ne contient aucune feuille.")
        worksheet = workbook[workbook.sheetnames[3]]
        rows = worksheet.iter_rows(min_row=1, max_row=2, values_only=True)
        headers = next(rows, ())
        values = next(rows, ())

        # La colonne A (index 0) contient une date et est volontairement ignorée.
        last = max((i for i, (h, v) in enumerate(zip(headers, values)) if i >= 1 and (h is not None or v is not None)), default=-1)
        if last < 1:
            raise ValueError("Aucune donnée trouvée après la première colonne (date).")
        points = []
        for i in range(1, last + 1):
            header = headers[i] if i < len(headers) else None
            value = values[i] if i < len(values) else None
            if value is None:
                raise ValueError(f"La cellule de la ligne 2, colonne {i+1} est vide.")
            if isinstance(value, bool) or not isinstance(value, Real):
                raise ValueError(f"La cellule de la ligne 2, colonne {i+1} n'est pas numérique : {value!r}.")
            label = str(header).strip() if header is not None else ""
            points.append({"indicator": label or f"Colonne {i+1}", "value": float(value)})
        if len(points) < 3:
            raise ValueError("Un diagramme radar nécessite au moins trois indicateurs numériques.")
        return worksheet.title, points
    finally:
        workbook.close()

@app.route("/", methods=["GET", "POST"])
def index():
    global latest_radar_data, latest_filename, latest_sheet_name
    error = filename = sheet_name = None
    points = None
    if request.method == "POST":
        uploaded = request.files.get("excel_file")
        if not uploaded or not uploaded.filename:
            error = "Sélectionnez un fichier Excel."
        else:
            filename = secure_filename(uploaded.filename)
            if Path(filename).suffix.lower() not in ALLOWED_EXTENSIONS:
                error = "Format non pris en charge. Utilisez .xlsx ou .xlsm."
            else:
                try:
                    sheet_name, points = extract_radar_data(uploaded)
                    latest_radar_data, latest_filename, latest_sheet_name = points, filename, sheet_name
                except ValueError as exc:
                    error = str(exc)
                except Exception:
                    error = "Impossible de lire ce fichier Excel. Vérifiez son format et qu'il n'est pas protégé."

    return render_template(
        "index.html", 
        error=error, 
        points=points, 
        filename=filename, 
        sheet_name=sheet_name)


@app.route("/api/radar")
def radar_api():
    if latest_radar_data is None:
        return jsonify({"error": "Aucun fichier Excel importé. Importez d'abord un fichier sur la page d'accueil."}), 404
    return jsonify({"filename": latest_filename, "sheet": latest_sheet_name, "data": latest_radar_data})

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
