import struct
import json

# Simulação de um Schema Registry simples
# Versão 1: Apenas 'id'
# Versão 2: 'id' e 'nome' (com default)
SCHEMAS = {
    1: {"fields": ["id"], "defaults": {}},
    2: {"fields": ["id", "nome"], "defaults": {"nome": "Desconhecido"}}
}

def serialize(data, version):
    """Serializa dados baseados na versão do esquema."""
    schema = SCHEMAS[version]
    payload = []
    for field in schema["fields"]:
        val = data.get(field, schema["defaults"].get(field))
        if isinstance(val, int):
            payload.append(struct.pack("i", val))
        else:
            payload.append(val.encode("utf-8"))
    return version, b"".join(payload)

def deserialize(blob, version, target_version):
    """Lê dados antigos com o esquema novo (Evolução)."""
    data = {}
    # Lógica: Se o leitor é V2 e o dado é V1, preenchemos o default
    schema_target = SCHEMAS[target_version]
    
    # Simulação de leitura binária simplificada
    # Em um sistema real, usaríamos Avro ou Protobuf para mapear campos
    if version == 1 and target_version == 2:
        data["id"] = struct.unpack("i", blob)[0]
        data["nome"] = SCHEMAS[2]["defaults"]["nome"]
    return data

# Teste de Evolução
# 1. Escritor V1 cria dado
v1_data = {"id": 101}
version, blob = serialize(v1_data, 1)

# 2. Leitor V2 lê dado V1
resultado = deserialize(blob, version, 2)

print(f"Dado original (V1): {v1_data}")
print(f"Dado lido (V2): {resultado}")

assert resultado["nome"] == "Desconhecido"
assert resultado["id"] == 101
print("Sucesso: Evolução de esquema validada com valor default.")