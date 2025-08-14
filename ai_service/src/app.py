
from flask import Flask, request, jsonify
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification, Trainer, TrainingArguments
from transformers import pipeline
import os
from datasets import Dataset
import numpy as np
from sklearn.metrics import accuracy_score

app = Flask(__name__)
MODEL_NAME = "distilbert-base-uncased"
tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
model = AutoModelForSequenceClassification.from_pretrained(MODEL_NAME, num_labels=4)
classifier = None
MODEL_DIR = "models"
os.makedirs(MODEL_DIR, exist_ok=True)

@app.route('/health')
def health():
    return jsonify(status="healthy", service="ai_service")

@app.route('/train', methods=['POST'])
def train():
    global classifier
    data = request.get_json()
    texts = data.get('texts', [])
    labels = data.get('labels', [])
    label_map = {"tesis": 0, "proyecto": 1, "informe": 2, "cotizacion": 3}
    encoded_labels = [label_map.get(lbl, 0) for lbl in labels]
    dataset = Dataset.from_dict({"text": texts, "label": encoded_labels})

    def tokenize_function(examples):
        return tokenizer(examples["text"], padding="max_length", truncation=True, max_length=512)

    tokenized_dataset = dataset.map(tokenize_function, batched=True)

    training_args = TrainingArguments(
        output_dir=MODEL_DIR,
        num_train_epochs=3,
        per_device_train_batch_size=8,
        save_steps=10,
        logging_dir=f'{MODEL_DIR}/logs',
        no_cuda=not torch.cuda.is_available()
    )

    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=tokenized_dataset,
        eval_dataset=tokenized_dataset,
        compute_metrics=lambda p: {"accuracy": accuracy_score(p.label_ids, np.argmax(p.predictions, axis=1))}
    )

    trainer.train()
    trainer.save_model(f"{MODEL_DIR}/fine_tuned_model")
    tokenizer.save_pretrained(f"{MODEL_DIR}/fine_tuned_model")
    classifier = pipeline("text-classification", model=model, tokenizer=tokenizer)
    return jsonify({"message": "Modelo entrenado y guardado"})

@app.route('/predict', methods=['POST'])
def predict():
    global classifier
    if classifier is None:
        return jsonify({"error": "El modelo no ha sido entrenado"}), 400
    text = request.get_json().get("text", "")
    result = classifier(text)
    return jsonify({"prediction": result[0]['label'], "confidence": result[0]['score']})
