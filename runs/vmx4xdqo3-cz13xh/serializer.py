import json
from typing import Any, Dict, List, Type, TypeVar, Callable
import uuid
from dataclasses import dataclass, asdict

# --- 1. Definição dos Tipos Customizados (Simulação do Domínio Vanusta) ---

@dataclass
class VanustaID:
    value: uuid.UUID

    def __eq__(self, other):
        return isinstance(other, VanustaID) and self.value == other.value

@dataclass
class Coordinate:
    lat: float
    lon: float

@dataclass
class StatusEnum:
    value: str # Ex: "ACTIVE", "INACTIVE"

@dataclass
class TimeSpan:
    seconds: int

@dataclass
class Reference:
    target_id: VanustaID

@dataclass
class OptionalField:
    value: Any = None

@dataclass
class ComplexVector:
    components: List[float]

@dataclass
class TimestampUTC:
    iso_string: str

@dataclass
class VersionedData:
    version: int
    payload: Dict[str, Any]

@dataclass
class NestedList:
    items: List[Coordinate]

T = TypeVar('T')

# --- 2. Mapeamento de Tipos e Funções de Conversão ---

TYPE_REGISTRY: Dict[Type, Callable[[Any], Any]] = {
    VanustaID: lambda obj: {"__type__": "VanustaID", "value": str(obj.value)},
    Coordinate: lambda obj: {"__type__": "Coordinate", "lat": obj.lat, "lon": obj.lon},
    StatusEnum: lambda obj: {"__type__": "StatusEnum", "value": obj.value},
    TimeSpan: lambda obj: {"__type__": "TimeSpan", "seconds": obj.seconds},
    Reference: lambda obj: {"__type__": "Reference", "target_id": {"__type__": "VanustaID", "value": str(obj.target_id.value}}},
    OptionalField: lambda obj: {"__type__": "OptionalField", "value": obj.value},
    ComplexVector: lambda obj: {"__type__": "ComplexVector", "components": obj.components},
    TimestampUTC: lambda obj: {"__type__": "TimestampUTC", "iso_string": obj.iso_string},
    VersionedData: lambda obj: {"__type__": "VersionedData", "version": obj.version, "payload": obj.payload},
    NestedList: lambda obj: {"__type__": "NestedList", "items": [
        {"__type__": "Coordinate", "lat": item.lat, "lon": item.lon} for item in obj.items
    ]}
}

# Mapeamento reverso para desserialização
TYPE_MAP: Dict[str, Type] = {
    "VanustaID": VanustaID,
    "Coordinate": Coordinate,
    "StatusEnum": StatusEnum,
    "TimeSpan": TimeSpan,
    "Reference": Reference,
    "OptionalField": OptionalField,
    "ComplexVector": ComplexVector,
    "TimestampUTC": TimestampUTC,
    "VersionedData": VersionedData,
    "NestedList": NestedList
}

# --- 3. Serializador Genérico ---

def custom_serializer(obj: Any) -> Any:
    """Intercepta tipos customizados e os converte para dicionários com tag de tipo."""
    if isinstance(obj, (VanustaID, Coordinate, StatusEnum, TimeSpan, Reference, OptionalField, ComplexVector, TimestampUTC, VersionedData, NestedList)):
        return TYPE_REGISTRY[type(obj)](obj)
    # Para dataclasses simples que não são tipos customizados específicos, usa asdict
    if hasattr(obj, '__dataclass_fields__'):
        return asdict(obj)
    return obj

def serialize_object(obj: Any) -> str:
    """Serializa um objeto usando o custom_serializer."""
    data = custom_serializer(obj)
    return json.dumps(data)

# --- 4. Deserializador Genérico ---

def custom_deserializer(dct: Dict[str, Any]) -> Any:
    """Reconstrói tipos customizados a partir de dicionários com tag de tipo."""
    if "__type__" in dct:
        type_name = dct["__type__"]
        if type_name in TYPE_MAP:
            TargetType = TYPE_MAP[type_name]
            
            # Lógica de reconstrução baseada no tipo
            if TargetType is VanustaID:
                return VanustaID(value=uuid.UUID(dct["value"]))
            elif TargetType is Coordinate:
                return Coordinate(lat=dct["lat"], lon=dct["lon"])
            elif TargetType is StatusEnum:
                return StatusEnum(value=dct["value"])
            elif TargetType is TimeSpan:
                return TimeSpan(seconds=dct["seconds"])
            elif TargetType is Reference:
                # Reconstruir a referência aninhada
                target_id_data = dct["target_id"]
                if target_id_data.get("__type__") == "VanustaID":
                    target_id = VanustaID(value=uuid.UUID(target_id_data["value"]))
                    return Reference(target_id=target_id)
                raise ValueError("Referência inválida no payload.")
            elif TargetType is OptionalField:
                return OptionalField(value=dct["value"])
            elif TargetType is ComplexVector:
                return ComplexVector(components=dct["components"])
            elif TargetType is TimestampUTC:
                return TimestampUTC(iso_string=dct["iso_string"])
            elif TargetType is VersionedData:
                return VersionedData(version=dct["version"], payload=dct["payload"])
            elif TargetType is NestedList:
                # Reconstruir lista de objetos aninhados
                items = [custom_deserializer(item) for item in dct["items"]]
                return NestedList(items=items)
    
    # Se não for um tipo customizado rastreado, tenta reconstruir como dataclass padrão
    if hasattr(dct, '__dataclass_fields__'):
        return TargetType(**dct)
        
    return dct

def deserialize_object(json_string: str) -> Any:
    """Deserializa uma string JSON usando o custom_deserializer."""
    data = json.loads(json_string)
    return custom_deserializer(data)

# --- 5. Experimento de Teste ---

def run_test():
    # 1. Criação de um objeto complexo contendo 10 tipos customizados
    test_id = VanustaID(value=uuid.uuid4())
    coord = Coordinate(lat=34.0, lon=-118.0)
    status = StatusEnum(value="ACTIVE")
    duration = TimeSpan(seconds=3600)
    ref = Reference(target_id=test_id)
    optional = OptionalField(value=None)
    vector = ComplexVector(components=[1.0, 2.5, 3.0])
    timestamp = TimestampUTC(iso_string="2024-01-01T10:00:00Z")
    versioned = VersionedData(version=2, payload={"data": "test"})
    nested = NestedList(items=[coord, Coordinate(lat=10.0, lon=20.0)])

    # Objeto raiz que contém todos os 10 tipos (incluindo o ID)
    root_object = {
        "id": test_id,
        "location": coord,
        "state": status,
        "duration": duration,
        "reference": ref,
        "optional": optional,
        "vector": vector,
        "time": timestamp,
        "version": versioned,
        "list": nested
    }
    
    # 2. Serialização
    json_output = serialize_object(root_object)
    
    # 3. Desserialização
    deserialized_object = deserialize_object(json_output)
    
    # 4. Verificação de Preservação de Dados (Comparação profunda)
    # Nota: Como o objeto raiz é um dict, comparamos o dict serializado com o dict original
    # e verificamos se os tipos internos foram restaurados corretamente.
    
    # Verificação de tipos restaurados (Exemplo: verificar o tipo da referência)
    restored_ref = deserialized_object["reference"]
    assert isinstance(restored_ref, Reference)
    assert isinstance(restored_ref.target_id, VanustaID)
    
    # Verificação de preservação de dados (comparação de valores chave)
    assert deserialized_object["id"].value == test_id.value
    assert deserialized_object["state"].value == "ACTIVE"
    assert deserialized_object["duration"].seconds == 3600
    assert deserialized_object["optional"].value is None
    assert deserialized_object["version"]["version"] == 2
    assert len(deserialized_object["list"].items) == 2
    
    print("✅ Teste de serialização/desserialização de 10 tipos customizados concluído com sucesso.")

if __name__ == "__main__":
    run_test()