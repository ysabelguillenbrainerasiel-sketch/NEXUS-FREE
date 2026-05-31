from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
import json

app = Flask(__name__)
CORS(app)

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "tinyllama"


@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json()

    if not data or "message" not in data:
        return jsonify({"error": "Se requiere el campo 'message' en el JSON."}), 400

    user_message = data["message"]

    try:
        ollama_response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL,
                "prompt": user_message,
                "stream": False
            },
            timeout=120
        )
        ollama_response.raise_for_status()
        result = ollama_response.json()
        reply = result.get("response", "Sin respuesta del modelo.")
        return jsonify({"response": reply})

    except requests.exceptions.ConnectionError:
        return jsonify({
            "error": "No se puede conectar a Ollama. ¿Está corriendo en localhost:11434?"
        }), 503

    except requests.exceptions.Timeout:
        return jsonify({
            "error": "Ollama tardó demasiado en responder. Intenta con un mensaje más corto."
        }), 504

    except Exception as e:
        return jsonify({"error": f"Error interno: {str(e)}"}), 500


if __name__ == "__main__":
    print("🚀 NEXUS Backend iniciado en http://127.0.0.1:5000")
    print(f"   Modelo: {MODEL}  →  Ollama: {OLLAMA_URL}")
    app.run(debug=True, port=5000)
