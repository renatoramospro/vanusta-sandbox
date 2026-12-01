import time
from flask import Flask, request, jsonify

app = Flask(__name__)

@app.route('/process', methods=['POST'])
def process_transaction():
    # Simula processamento rápido (latência < 150ms)
    time.sleep(0.05) # 50ms de processamento
    return jsonify({"status": "processed"}), 200

if __name__ == '__main__':
    # Rodar em thread ou processo separado seria ideal, mas para POC simples:
    # Nota: Em um ambiente de execução descartável, rodar um servidor Flask em foreground
    # impede a execução subsequente do k6. Isso requer orquestração externa.
    # Para fins de demonstração de conceito, assumimos que o servidor está acessível em 8080.
    print("Mock Server starting on http://localhost:8080. Press Ctrl+C to stop.")
    # Usando host='0.0.0.0' para acessibilidade local
    app.run(host='0.0.0.0', port=8080, debug=False)