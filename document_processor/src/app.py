
from flask import Flask, request, jsonify
import os

app = Flask(__name__)
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

@app.route('/health')
def health():
    return jsonify(status="healthy", service="document_processor")

@app.route('/process', methods=['POST'])
def process():
    if 'file' not in request.files:
        return jsonify(error="No file"), 400
    file = request.files['file']
    if file.filename == '':
        return jsonify(error="No filename"), 400
    file.save(os.path.join(UPLOAD_FOLDER, file.filename))
    return jsonify(message="Processed", text="Texto extraído del documento")
