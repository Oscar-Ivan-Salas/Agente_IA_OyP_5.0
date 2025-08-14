
from flask import Flask, jsonify, send_file
import os

app = Flask(__name__)
REPORTS_FOLDER = 'reports'
os.makedirs(REPORTS_FOLDER, exist_ok=True)

@app.route('/health')
def health():
    return jsonify(status="healthy", service="report_generator")

@app.route('/generate', methods=['POST'])
def generate():
    with open(os.path.join(REPORTS_FOLDER, "reporte.pdf"), "w") as f:
        f.write("%PDF-1.4 Simulado")
    return jsonify(message="Reporte generado", url="/download/reporte.pdf")

@app.route('/download/<filename>')
def download(filename):
    return send_file(os.path.join(REPORTS_FOLDER, filename), as_attachment=True)
