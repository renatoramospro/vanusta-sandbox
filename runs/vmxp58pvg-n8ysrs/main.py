import struct

# Tipos: 1=int32, 2=string, 3=int64
TYPE_MAP = {1: 'i', 2: 's', 3: 'q'}

def serialize(data, schema):
    blob = b""
    for name, value in data.items():
        field_id = schema[name]['id']
        t = schema[name]['type']
        if t == 1: # int32
            blob += struct.pack(">BB i", field_id, t, value)
        elif t == 3: # int64
            blob += struct.pack(">BB q", field_id, t, value)
        elif t == 2: # string
            encoded = value.encode('utf-8')
            # Usamos 4 bytes para o comprimento para suportar > 255 bytes
            blob += struct.pack(">BB I", field_id, t, len(encoded)) + encoded
    return blob

def deserialize(blob, reader_schema):
    data = {}
    i = 0
    while i < len(blob):
        field_id, type_id = struct.unpack(">BB", blob[i:i+2])
        i += 2
        
        # Busca metadados no schema do leitor
        field_meta = next((m for m in reader_schema.values() if m['id'] == field_id), None)
        
        if field_meta:
            if type_id == 1:
                val = struct.unpack(">i", blob[i:i+4])[0]
                i += 4
            elif type_id == 3:
                val = struct.unpack(">q", blob[i:i+8])[0]
                i += 8
            elif type_id == 2:
                length = struct.unpack(">I", blob[i:i+4])[0]
                i += 4
                val = blob[i:i+length].decode('utf-8')
                i += length
            
            # Validação de tipo: evita corrupção se o ID for reusado com tipo diferente
            if field_meta['type'] == type_id:
                data[next(n for n, m in reader_schema.items() if m['id'] == field_id)] = val
        else:
            # Pula campo desconhecido (Forward Compatibility)
            if type_id in [1]: i += 4
            elif type_id in [3]: i += 8
            elif type_id == 2:
                length = struct.unpack(">I", blob[i:i+4])[0]
                i += 4 + length
                
    # Defaults
    for name, meta in reader_schema.items():
        if name not in data and 'default' in meta:
            data[name] = meta['default']
    return data

# Teste de Promoção int->long e Strings longas
SCHEMA_V2 = {'id': {'id': 1, 'type': 3}, 'nome': {'id': 2, 'type': 2, 'default': 'N/A'}}
long_val = 5_000_000_000
blob = serialize({'id': long_val, 'nome': 'A' * 300}, {'id': {'id': 1, 'type': 3}, 'nome': {'id': 2, 'type': 2}})
res = deserialize(blob, SCHEMA_V2)

print(f"Resultado: {res['id'] == long_val and len(res['nome']) == 300}")
assert res['id'] == long_val
assert len(res['nome']) == 300