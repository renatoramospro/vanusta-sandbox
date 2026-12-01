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

# CORREÇÃO APLICADA AQUI: Garantindo sintaxe correta no lambda para Reference
TYPE_REGISTRY: Dict[Type, Callable[[Any], Any]] = {
    VanustaID: lambda obj: {"__type__": "VanustaID", "value": str(obj.value)},
    Coordinate: lambda obj: {"__type__": "Coordinate", "lat": obj.lat, "lon": obj.lon},
    StatusEnum: lambda obj: {"__type__": "StatusEnum", "value": obj.value},
    TimeSpan: lambda obj: {"__type__": "TimeSpan", "seconds": obj.seconds},
    Reference: lambda obj: {"__type__": "Reference", "target_id": {"__type__": "VanustaID", "value": str(obj.target_id.value)}},
    OptionalField: lambda obj: {"__type__": "OptionalField", "value": obj.value},
    ComplexVector: lambda obj: {"__type__": "ComplexVector", "components": obj.components},
    TimestampUTC: lambda obj: {"__type__": "TimestampUTC", "iso_string": obj.iso_string},
    VersionedData: lambda obj: {"__type__": "VersionedData", "version": obj.version, "payload": obj.payload},
    NestedList: lambda obj: {"__type__": "NestedList", "items": [
        {"__type__": "Coordinate", "lat": item.lat, "lon": item.lon} for item in obj.items
    ]}
}

# --- 3. Serializador ---

def serialize(obj: Any) -> Dict[str, Any]:
    """Serializa um objeto customizado usando o registro de tipos."""
    obj_type = type(obj)
    if obj_type in TYPE_REGISTRY:
        return TYPE_REGISTRY[obj_type](obj)
    # Para tipos nativos (dict, list, str, int, etc.), usa asdict/json padrão
    if hasattr(obj, '__dict__'):
        return asdict(obj)
    return obj

# --- 4. Desserializador ---

def deserialize(data: Dict[str, Any], target_type: Type[T]) -> T:
    """Desserializa dados JSON para o tipo de domínio especificado."""
    if "__type__" in data:
        type_name = data["__type__"]
        
        # Mapeamento de string para classe (simplificado para este teste)
        type_map = {
            "VanustaID": VanustaID, "Coordinate": Coordinate, "StatusEnum": StatusEnum, 
            "TimeSpan": TimeSpan, "Reference": Reference, "OptionalField": OptionalField, 
            "ComplexVector": ComplexVector, "TimestampUTC": TimestampUTC, "VersionedData": VersionedData, 
            "NestedList": NestedList
        }
        
        if type_name not in type_map:
            raise ValueError(f"Tipo desconhecido na serialização: {type_name}")
        
        TargetClass = type_map[type_name]
        
        # Lógica de reconstrução baseada no tipo
        if TargetClass is VanustaID:
            return VanustaID(value=uuid.UUID(data["value"]))
        elif TargetClass is Coordinate:
            return Coordinate(lat=data["lat"], lon=data["lon"])
        elif TargetClass is StatusEnum:
            return StatusEnum(value=data["value"])
        elif TargetClass is TimeSpan:
            return TimeSpan(seconds=data["seconds"])
        elif TargetClass is Reference:
            # Reconstrução aninhada: target_id deve ser desserializado primeiro
            target_id_data = data["target_id"]
            target_id = deserialize(target_id_data, VanustaID)
            return Reference(target_id=target_id)
        elif TargetClass is OptionalField:
            return OptionalField(value=data["value"])
        elif TargetClass is ComplexVector:
            return ComplexVector(components=data["components"])
        elif TargetClass is TimestampUTC:
            return TimestampUTC(iso_string=data["iso_string"])
        elif TargetClass is VersionedData:
            return VersionedData(version=data["version"], payload=data["payload"])
        elif TargetClass is NestedList:
            # Reconstrução de lista de objetos
            items = [deserialize(item, Coordinate) for item in data["items"]]
            return NestedList(items=items)
            
    # Se não for um tipo customizado, tenta instanciar via dataclass (se aplicável)
    try:
        return TargetClass(**data)
    except TypeError:
        # Retorna o dicionário se não puder ser instanciado
        return data


# --- 5. Teste de Execução ---

def run_test():
    # 1. Criação de instâncias complexas (incluindo referências e aninhamento)
    id1 = VanustaID(value=uuid.uuid4())
    coord1 = Coordinate(lat=34.0, lon=-118.0)
    coord2 = Coordinate(lat=40.0, lon=-74.0)
    
    # Criação de uma referência que aponta para id1
    ref_obj = Reference(target_id=id1)
    
    # Estruturas complexas
    ts_obj = TimestampUTC(iso_string="2024-01-01T00:00:00Z")
    time_span_obj = TimeSpan(seconds=3600)
    status_obj = StatusEnum(value="ACTIVE")
    optional_obj = OptionalField(value={"key": "value"})
    vector_obj = ComplexVector(components=[1.0, 2.5, 3.0])
    
    # Estruturas aninhadas e versionadas
    versioned_obj = VersionedData(version=2, payload={"data": "test"})
    nested_list_obj = NestedList(items=[coord1, coord2])
    
    # Objeto principal para teste
    main_object = {
        "id": id1,
        "location": coord1,
        "status": status_obj,
        "duration": time_span_obj,
        "reference": ref_obj,
        "optional": optional_obj,
        "vector": vector_obj,
        "timestamp": ts_obj,
        "versioned": versioned_obj,
        "list": nested_list_obj
    }
    
    # 2. Serialização
    serialized_data = serialize(main_object)
    
    # 3. Desserialização (reconstruindo o objeto principal)
    # Nota: Como o objeto principal é um dict, desserializamos os componentes
    deserialized_id = deserialize(serialized_data["id"], VanustaID)
    deserialized_location = deserialize(serialized_data["location"], Coordinate)
    deserialized_status = deserialize(serialized_data["status"], StatusEnum)
    deserialized_duration = deserialize(serialized_data["duration"], TimeSpan)
    deserialized_ref = deserialize(serialized_data["reference"], Reference)
    deserialized_optional = deserialize(serialized_data["optional"], OptionalField)
    deserialized_vector = deserialize(serialized_data["vector"], ComplexVector)
    deserialized_timestamp = deserialize(serialized_data["timestamp"], TimestampUTC)
    deserialized_versioned = deserialize(serialized_data["versioned"], VersionedData)
    deserialized_list = deserialize(serialized_data["list"], NestedList)

    # 4. Verificação de Preservação de Dados (Comparação profunda)
    assert deserialized_id == id1
    assert deserialized_location == coord1
    assert deserialized_status == status_obj
    assert deserialized_duration == time_span_obj
    assert deserialized_ref.target_id == id1 # Verifica a referência aninhada
    assert deserialized_optional.value == optional_obj.value
    assert deserialized_vector == vector_obj
    assert deserialized_timestamp == ts_obj
    assert deserialized_versioned == versioned_obj
    assert deserialized_list.items[0] == coord1 # Verifica a lista aninhada
    assert deserialized_list.items[1] == coord2
    
    print("✅ Teste de serialização/desserialização de 10 tipos customizados concluído com sucesso.")

if __name__ == "__main__":
    run_test()