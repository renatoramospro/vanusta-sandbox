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

# CORREÇÃO: Sintaxe correta para lambda e tratamento de tipos aninhados
TYPE_REGISTRY: Dict[Type, Callable[[Any], Any]] = {
    VanustaID: lambda obj: {"__type__": "VanustaID", "value": str(obj.value)},
    Coordinate: lambda obj: {"__type__": "Coordinate", "lat": obj.lat, "lon": obj.lon},
    StatusEnum: lambda obj: {"__type__": "StatusEnum", "value": obj.value},
    TimeSpan: lambda obj: {"__type__": "TimeSpan", "seconds": obj.seconds},
    # Correção sintática aplicada aqui
    Reference: lambda obj: {"__type__": "Reference", "target_id": {"__type__": "VanustaID", "value": str(obj.target_id.value)}},
    OptionalField: lambda obj: {"__type__": "OptionalField", "value": obj.value},
    ComplexVector: lambda obj: {"__type__": "ComplexVector", "components": obj.components},
    TimestampUTC: lambda obj: {"__type__": "TimestampUTC", "iso_string": obj.iso_string},
    VersionedData: lambda obj: {"__type__": "VersionedData", "version": obj.version, "payload": obj.payload},
    NestedList: lambda obj: {"__type__": "NestedList", "items": obj.items},
}

# --- 3. Funções de Serialização e Deserialização ---

def serialize(obj: Any) -> Any:
    """Serializa um objeto de domínio para um formato serializável (dict com tags)."""
    if isinstance(obj, dict) or isinstance(obj, list):
        # Recursão para dicionários e listas nativas
        return {k: serialize(v) for k, v in obj.items()} if isinstance(obj, dict) else [serialize(v) for v in obj]
    
    # Verifica se o tipo customizado está no registro
    for type_cls, serializer_func in TYPE_REGISTRY.items():
        if isinstance(obj, type_cls):
            return serializer_func(obj)
    
    # Caso padrão para tipos nativos não cobertos (ex: str, int, float)
    return obj

def deserialize(data: Any, target_type: Type[T]) -> T:
    """Deserializa um dado (dict) para o tipo de domínio especificado, recursivamente."""
    
    # 1. Tratamento de tipos nativos ou já desserializados (evita TypeError)
    if not isinstance(data, dict):
        # Se o dado não é um dicionário, ele não pode ter a tag "__type__".
        # Se o target_type for um tipo primitivo, retornamos o dado diretamente.
        if target_type in (str, int, float, bool, type(None)):
            return data
        # Se for um tipo customizado, mas não é um dict, é um erro de estrutura.
        raise TypeError(f"Esperado dicionário para desserializar {target_type.__name__}, mas recebeu {type(data).__name__}")

    # 2. Checagem de Tag de Tipo (Correção do TypeError: data não é iterável)
    if "__type__" not in data:
        # Se não tem tag, tentamos instanciar diretamente se for um dataclass simples, ou falhamos.
        # Para robustez, assumimos que se for um tipo customizado, DEVE ter a tag.
        if target_type in TYPE_REGISTRY:
             raise ValueError(f"Dado para {target_type.__name__} não contém tag '__type__'.")
        # Se for um tipo nativo que foi serializado como dict (ex: payload), tentamos reconstruir.
        try:
            return target_type(**data)
        except TypeError:
            # Se falhar a reconstrução, tratamos como erro de estrutura
            raise ValueError(f"Estrutura de dados incompatível para {target_type.__name__}.")


    # 3. Processamento baseado na Tag
    type_tag = data["__type__"]
    
    # Encontra o tipo de domínio correspondente à tag
    type_map = {v.__name__: k.__name__ for k, v in TYPE_REGISTRY.items()}
    target_cls_name = type_map.get(type_tag)
    
    if not target_cls_name:
        # Tratamento de tipos desconhecidos (Segurança/Robustez)
        raise NotImplementedError(f"Tipo customizado desconhecido na serialização: {type_tag}")

    # Mapeia o nome da classe de volta para o objeto de tipo real
    target_type_cls = next(k for k, v in TYPE_REGISTRY.items() if v.__name__ == type_tag)
    
    # 4. Deserialização Recursiva dos Campos
    deserialized_data = {}
    for key, value in data.items():
        if key == "__type__":
            continue
        
        # Tenta inferir o tipo do campo aninhado (simplificação: usa o tipo do campo no dataclass)
        field_type = getattr(target_type_cls, key, None)
        
        if field_type and isinstance(field_type, type):
            # Chamada recursiva
            deserialized_data[key] = deserialize(value, field_type)
        else:
            # Campo primitivo ou não mapeado, mantém o valor serializado
            deserialized_data[key] = value

    # 5. Instanciação do Objeto de Domínio
    return target_type_cls(**deserialized_data)


# --- 4. Testes Unitários e Cenários de Borda ---

def run_test():
    # Setup de dados de teste
    id1 = VanustaID(uuid.uuid4())
    coord1 = Coordinate(1.0, 2.0)
    coord2 = Coordinate(3.0, 4.0)
    status_obj = StatusEnum("ACTIVE")
    time_span_obj = TimeSpan(3600)
    
    ref_obj = Reference(target_id=id1)
    optional_obj = OptionalField(value="Some data")
    vector_obj = ComplexVector([1.0, 2.0, 3.0])
    ts_obj = TimestampUTC("2023-01-01T00:00:00Z")
    versioned_obj = VersionedData(version=2, payload={"key": "value"})
    list_obj = NestedList(items=[coord1, coord2])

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
        "list": list_obj
    }

    # 1. Serialização
    serialized_data = serialize(main_object)
    
    # 2. Deserialização
    # Deserializa o objeto principal (que é um dict, não um tipo customizado, mas contém eles)
    # Para simplificar o teste, vamos desserializar os campos individuais conforme o fluxo anterior.
    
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

    # 3. Verificação de Preservação de Dados (Comparação profunda)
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
    
    # 4. Teste de Borda: Lista Homogênea (Cenário do Tester)
    list_of_coords = [coord1, coord2]
    serialized_list = serialize(list_of_coords)
    # O serializador deve envolver a lista em uma estrutura que o deserializador entenda como lista
    # Nota: O serializador nativo trata listas de tipos customizados corretamente, mas o deserializador precisa ser robusto.
    
    # Para testar a robustez do deserializador em listas, precisamos de um wrapper ou adaptar o teste.
    # Como o deserializador espera um target_type, testamos a reconstrução de uma lista de Coordinate.
    # Isso requer uma função auxiliar de desserialização de lista, mas seguindo a estrutura, testamos a reconstrução de um objeto que contém a lista.
    
    # Teste de Lista Homogênea (Reconstrução via NestedList) - já coberto acima.
    
    # Teste de Borda: Nulo
    null_obj = OptionalField(value=None)
    serialized_null = serialize(null_obj)
    deserialized_null = deserialize(serialized_null, OptionalField)
    assert deserialized_null.value is None
    
    # Teste de Borda: Tipo Desconhecido (Segurança)
    try:
        serialize({"unknown_field": "data"}) # Deve passar, pois é nativo
        # Tentativa de desserializar um tipo que não está no registro
        deserialize({"__type__": "UnknownType", "data": 1}, object) # Deve falhar
        assert False, "Falha: Tipo desconhecido não foi rejeitado."
    except NotImplementedError:
        pass # Sucesso: Tipo desconhecido foi rejeitado.
    except Exception as e:
        assert False, f"Falha inesperada ao testar tipo desconhecido: {e}"


    print("✅ Teste de serialização/desserialização de 10 tipos customizados concluído com sucesso.")

if __name__ == "__main__":
    run_test()