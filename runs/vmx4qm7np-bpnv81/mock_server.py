import time
from flask import Flask, request, jsonify
import threading

app = Flask(__name__)

@app.route('/process', methods=['POST'])
def process_transaction():
    # Simula o trabalho crítico com um atraso para testar latência
    time.sleep(0.05) # 50ms de latência simulada
    return jsonify({"status": "processed", "id": 1}), 200

def run_server():
    # Configura o servidor para rodar em background
    app.run(host='0.0.0.0', port=8080, debug=False, use_reloader=False)

# Inicia o servidor em uma thread separada para que o script principal possa continuar
server_thread = threading.Thread(target=run_server)
server_thread.daemon = True
server_thread.start()

# Espera um momento para o servidor iniciar completamente
time.sleep(3)
print("Mock Server iniciado em http://localhost:8080")