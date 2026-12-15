import struct

# Formato: [FieldID: 1 byte][Type: 1 byte][Length: 1 byte][Value: N bytes]
# Tipos: 1=int, 2=string

def serialize(data, schema_map):
    blob = b""
    for field_name, value in data.items():
        field_id = schema_map[field_name]['id']
        if isinstance(value, int):
            blob += struct.pack("BBB", field_id, 1, 4) + struct.pack("i", value)
        elif isinstance(value, str):
            encoded = value.encode('utf-8')
            blob += struct.pack("BBB", field_id, 2, len(encoded)) + encoded
    return blob

def deserialize(blob, target_schema):
    data = {}
    i = 0
    while i < len(blob):
        field_id, type_id, length = struct.unpack("BBB", blob[i:i+3])
        i += 3
        value_bytes = blob[i:i+length]
        i += length
        
        # Mapeia ID de volta para nome
        field_name = next((name for name, meta in target_schema.items() if meta['id'] == field_id), None)
        
        if field_name:
            if type_id == 1: data[field_name] = struct.unpack("i", value_bytes)[0]
            elif type_id == 2: data[field_name] = value_bytes.decode('utf-8')
    
    # Preenche defaults para campos ausentes (Backward Compatibility)
    for name, meta in target_schema.items():
        if name not in data and 'default' in meta:
            data[name] = meta['default']
    return data

# Esquema V2 (id=1, nome=2)
SCHEMA_V2 = {'id': {'id': 1}, 'nome': {'id': 2, 'default': 'Desconhecido'}}

# Simulação: Dado V1 (apenas ID) lido como V2
blob_v1 = serialize({'id': 99}, {'id': {'id': 1}})
resultado = deserialize(blob_v1, SCHEMA_V2)

print(f"Resultado da leitura: {resultado}")
assert resultado['id'] == 99
assert resultado['nome'] == 'Desconhecido'
print("Sucesso: Compatibilidade backward via ID de campo.")