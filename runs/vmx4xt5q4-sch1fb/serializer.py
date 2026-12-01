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

# Mapeamento de Classe -> Serializador
TYPE_REGISTRY_CLASS: Dict[Type, Callable[[Any], Any]] = {
    VanustaID: lambda obj: {"__type__": "VanustaID", "value": str(obj.value)},
    Coordinate: lambda obj: {"__type__": "Coordinate", "lat": obj.lat, "lon": obj.lon},
    StatusEnum: lambda obj: {"__type__": "StatusEnum", "value": obj.value},
    TimeSpan: lambda obj: {"__type__": "TimeSpan", "seconds": obj.seconds},
    Reference: lambda obj: {"__type__": "Reference", "target_id": {"__type__": "VanustaID", "value": str(obj.target_id.value)}},
    OptionalField: lambda obj: {"__type__": "OptionalField", "value": obj.value},
    ComplexVector: lambda obj: {"__type__": "ComplexVector", "components": obj.components},
    TimestampUTC: lambda obj: {"__type__": "TimestampUTC", "iso_string": obj.iso_string},
    VersionedData: lambda obj: {"__type__": "VersionedData", "version": obj.version, "payload": obj.payload},
    NestedList: lambda obj: {"__type__": "NestedList", "items": obj.items},
}

# Mapeamento de Tag (string) -> Classe
TYPE_REGISTRY_TAG: Dict[str, Type] = {
    "VanustaID": VanustaID,
    "Coordinate": Coordinate,
    "StatusEnum": StatusEnum,
    "TimeSpan": TimeSpan,
    "Reference": Reference,
    "OptionalField": OptionalField,
    "ComplexVector": ComplexVector,
    "TimestampUTC": TimestampUTC,
    "VersionedData": VersionedData,
    "NestedList": NestedList,
}

# --- 3. Funções de Serialização e Deserialização ---

def serialize(obj: Any) -> Any:
    """Serializa um objeto de domínio para um formato serializável (dict com tags)."""
    if isinstance(obj, dict) or isinstance(obj, list):
        # Recursão para dicionários e listas nativas
        return {k: serialize(v) for k, v in obj.items()} if isinstance(obj, dict) else [serialize(v) for v in obj]
    
    # Verifica se o tipo customizado está no registro
    for type_cls, serializer_func in TYPE_REGISTRY_CLASS.items():
        if isinstance(obj, type_cls):
            return serializer_func(obj)
    
    # Caso padrão para tipos nativos não cobertos (ex: str, int, float)
    return obj

def deserialize(data: Any, target_type: Type[T]) -> T:
    """Deserializa um dado (dict) para o tipo de domínio especificado, recursivamente."""
    
    # 1. Validação de tipo de entrada (Correção do TypeError anterior)
    if not isinstance(data, dict):
        # Se não for um dicionário, assumimos que é um tipo primitivo já desserializado (ex: str, int)
        # Se o target_type for um primitivo, retornamos o dado. Caso contrário, falha.
        if target_type in (str, int, float, bool, type(None)):
            return data
        raise TypeError(f"Dado não é um dicionário, mas o tipo alvo {target_type.__name__} espera uma estrutura.")

    # 2. Tratamento de Tipo Customizado via Tag (Correção do NotImplementedError)
    if "__type__" in data:
        type_tag = data["__type__"]
        
        if type_tag not in TYPE_REGISTRY_TAG:
            # Segurança: Tipo desconhecido
            raise NotImplementedError(f"Tipo customizado desconhecido na serialização: {type_tag}")
        
        target_cls = TYPE_REGISTRY_TAG[type_tag]
        
        # 3. Desserialização recursiva dos campos
        field_data = {k: deserialize(v, getattr(target_cls, k)) for k, v in data.items()}
        
        # Instanciação do objeto de domínio
        return target_cls(**field_data)

    # 4. Caso Nativo (Dicionário sem tag, ex: payload de VersionedData)
    # Se o target_type for um dicionário (ou um tipo que aceita dict), recursão nos campos.
    if target_type in (dict,):
        return {k: deserialize(v, type(v)) for k, v in data.items()}
    
    # Se for um tipo de domínio sem tag (não deve ocorrer se o serializador for correto, mas para robustez)
    # Tentativa de instanciar com todos os campos presentes (útil para VersionedData.payload)
    try:
        return target_type(**data)
    except TypeError:
        # Se falhar, retorna o dicionário como fallback, indicando que não é um objeto instanciável
        return data


def run_test():
    # --- Teste de Preservação de 10 Tipos Customizados ---
    
    # 1. Criação de um objeto complexo contendo todos os 10 tipos
    id_val = VanustaID(value=uuid.uuid4())
    coord_val = Coordinate(lat=34.0, lon=-118.0)
    status_val = StatusEnum(value="ACTIVE")
    time_val = TimeSpan(seconds=3600)
    ref_val = Reference(target_id=id_val)
    opt_val = OptionalField(value=None)
    vec_val = ComplexVector(components=[1.0, 2.0, 3.0])
    ts_val = TimestampUTC(iso_string="2024-01-01T00:00:00Z")
    version_val = VersionedData(version=1, payload={"key": "value"})
    list_val = NestedList(items=[coord_val, Coordinate(lat=10.0, lon=20.0)])

    # Objeto raiz de teste
    root_object = {
        "id": id_val,
        "location": coord_val,
        "status": status_val,
        "duration": time_val,
        "reference": ref_val,
        "optional": opt_val,
        "vector": vec_val,
        "timestamp": ts_val,
        "version_data": version_val,
        "coordinates_list": list_val
    }

    # Serialização
    serialized_data = serialize(root_object)
    
    # Deserialização (Usamos dict como target_type para o nível raiz)
    deserialized_data = deserialize(serialized_data, dict)

    # Verificação de Preservação de Dados (Comparação profunda)
    # Nota: Comparação de UUIDs e floats deve ser robusta.
    assert deserialized_data["id"] == id_val
    assert deserialized_data["location"] == coord_val
    assert deserialized_data["status"] == status_val
    assert deserialized_data["duration"] == time_val
    assert deserialized_data["reference"].target_id == id_val
    assert deserialized_data["optional"].value is None
    assert deserialized_data["vector"].components == [1.0, 2.0, 3.0]
    assert deserialized_data["timestamp"].iso_string == "2024-01-01T00:00:00Z"
    assert deserialized_data["version_data"].version == 1
    assert deserialized_data["coordinates_list"].items[0] == coord_val
    
    # --- Teste de Borda: Nulo ---
    null_obj = OptionalField(value=None)
    serialized_null = serialize(null_obj)
    deserialized_null = deserialize(serialized_null, OptionalField)
    assert deserialized_null.value is None
    
    # --- Teste de Borda: Tipo Desconhecido (Segurança) ---
    try:
        # Tentativa de desserializar um tipo que não está no registro
        deserialize({"__type__": "UnknownType", "data": 1}, object)
        assert False, "Falha: Tipo desconhecido não foi rejeitado."
    except NotImplementedError:
        pass # Sucesso: Tipo desconhecido foi rejeitado.
    except Exception as e:
        assert False, f"Falha inesperada ao testar tipo desconhecido: {e}"

    print("✅ Teste de serialização/desserialização de 10 tipos customizados concluído com sucesso.")

if __name__ == "__main__":
    run_test()