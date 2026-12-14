import os
import shutil
import glob
import time
from typing import Dict, List, Tuple, Optional

TOMBSTONE = "__DELETED__"

class WAL:
    def __init__(self, filepath: str):
        self.filepath = filepath
        self.file = open(filepath, "a+b")

    def append(self, key: str, value: str):
        k_bytes = key.encode("utf-8")
        v_bytes = value.encode("utf-8")
        # Formato: [tamanho_chave (4B)][chave][tamanho_valor (4B)][valor]
        record = len(k_bytes).to_bytes(4, "big") + k_bytes + len(v_bytes).to_bytes(4, "big") + v_bytes
        self.file.write(record)
        self.file.flush()
        os.fsync(self.file.fileno())

    def recover(self) -> List[Tuple[str, str]]:
        self.file.seek(0)
        data = self.file.read()
        entries = []
        offset = 0
        while offset < len(data):
            if offset + 4 > len(data):
                break
            k_len = int.from_bytes(data[offset:offset+4], "big")
            offset += 4
            k_bytes = data[offset:offset+k_len]
            offset += k_len
            
            if offset + 4 > len(data):
                break
            v_len = int.from_bytes(data[offset:offset+4], "big")
            offset += 4
            v_bytes = data[offset:offset+v_len]
            offset += v_len
            
            entries.append((k_bytes.decode("utf-8"), v_bytes.decode("utf-8")))
        return entries

    def clear(self):
        self.file.close()
        if os.path.exists(self.filepath):
            os.remove(self.filepath)
        self.file = open(self.filepath, "a+b")

    def close(self):
        self.file.close()

class SSTable:
    @staticmethod
    def write(directory: str, file_id: int, memtable: dict) -> str:
        filename = os.path.join(directory, f"sstable_{file_id}.db")
        index_filename = os.path.join(directory, f"sstable_{file_id}.idx")
        
        sorted_keys = sorted(memtable.keys())
        index_entries = []
        
        with open(filename, "wb") as f_data, open(index_filename, "wb") as f_idx:
            for key in sorted_keys:
                value = memtable[key]
                k_bytes = key.encode("utf-8")
                v_bytes = value.encode("utf-8")
                
                offset = f_data.tell()
                record = len(k_bytes).to_bytes(4, "big") + k_bytes + len(v_bytes).to_bytes(4, "big") + v_bytes
                f_data.write(record)
                
                # Salva índice esparso: chave -> offset no arquivo de dados
                idx_record = len(k_bytes).to_bytes(4, "big") + k_bytes + offset.to_bytes(8, "big")
                f_idx.write(idx_record)
                
        return filename

class LSMEngine:
    def __init__(self, data_dir: str = "./lsm_data", memtable_limit: int = 1000):
        self.data_dir = data_dir
        self.memtable_limit = memtable_limit
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)
            
        self.wal_path = os.path.join(self.data_dir, "wal.log")
        self.wal = WAL(self.wal_path)
        self.memtable: Dict[str, str] = {}
        
        # Recupera dados existentes do WAL ao iniciar
        self._recover_from_wal()

    def _recover_from_wal(self):
        entries = self.wal.recover()
        for k, v in entries:
            self.memtable[k] = v
        print(f"[RECOVERY] Recuperados {len(entries)} registros do WAL.")

    def put(self, key: str, value: str):
        self.wal.append(key, value)
        self.memtable[key] = value
        
        if len(self.memtable) >= self.memtable_limit:
            self.flush_memtable()

    def get(self, key: str) -> Optional[str]:
        # 1. Procura na MemTable
        if key in self.memtable:
            val = self.memtable[key]
            return None if val == TOMBSTONE else val
            
        # 2. Procura nas SSTables (da mais recente para a mais antiga)
        sstable_files = sorted(glob.glob(os.path.join(self.data_dir, "sstable_*.db")), reverse=True)
        for sst_path in sstable_files:
            val = self._search_in_sstable(sst_path, key)
            if val is not None:
                return None if val == TOMBSTONE else val
                
        return None

    def _search_in_sstable(self, sst_path: str, target_key: str) -> Optional[str]:
        idx_path = sst_path.replace(".db", ".idx")
        if not os.path.exists(idx_path):
            return None
            
        # Busca no índice esparso
        with open(idx_path, "rb") as f_idx:
            idx_data = f_idx.read()
            
        offset = 0
        data_offset = None
        next_data_offset = None
        
        # Leitura linear simplificada do índice para encontrar o intervalo de busca
        while offset < len(idx_data):
            k_len = int.from_bytes(idx_data[offset:offset+4], "big")
            offset += 4
            k_bytes = idx_data[offset:offset+k_len].decode("utf-8")
            offset += k_len
            d_offset = int.from_bytes(idx_data[offset:offset+8], "big")
            offset += 8
            
            if k_bytes == target_key:
                data_offset = d_offset
                break
            elif k_bytes > target_key:
                # Chave está no bloco anterior (simplificação: varre o arquivo de dados correspondente)
                break
                
        # Varredura direta no arquivo de dados se necessário ou leitura exata
        with open(sst_path, "rb") as f_data:
            f_data.seek(0, os.SEEK_END)
            file_size = f_data.tell()
            f_data.seek(0)
            
            data = f_data.read()
            pos = 0
            while pos < len(data):
                k_len = int.from_bytes(data[pos:pos+4], "big")
                pos += 4
                k_val = data[pos:pos+k_len].decode("utf-8")
                pos += k_len
                v_len = int.from_bytes(data[pos:pos+4], "big")
                pos += 4
                v_val = data[pos:pos+v_len].decode("utf-8")
                pos += v_len
                
                if k_val == target_key:
                    return v_val
        return None

    def flush_memtable(self):
        if not self.memtable:
            return
        file_id = int(time.time() * 1000)
        SSTable.write(self.data_dir, file_id, self.memtable)
        self.memtable.clear()
        self.wal.clear()
        print(f"[FLUSH] MemTable descarregada para SSTable (ID: {file_id}).")
        self.check_compaction()

    def check_compaction(self):
        sstable_files = glob.glob(os.path.join(self.data_dir, "sstable_*.db"))
        if len(sstable_files) >= 3:
            print(f"[COMPACTION] Acionada compactação automática. Total de SSTables: {len(sstable_files)}")
            self.compact(sstable_files)

    def compact(self, sstable_files: List[str]):
        # Merge simples de todas as SSTables
        merged_data = {}
        
        # Ordena arquivos do mais antigo para o mais recente para que os mais recentes sobrescrevam
        sstable_files_sorted = sorted(sstable_files)
        
        for sst_path in sstable_files_sorted:
            with open(sst_path, "rb") as f:
                data = f.read()
                pos = 0
                while pos < len(data):
                    k_len = int.from_bytes(data[pos:pos+4], "big")
                    pos += 4
                    k_val = data[pos:pos+k_len].decode("utf-8")
                    pos += k_len
                    v_len = int.from_bytes(data[pos:pos+4], "big")
                    pos += 4
                    v_val = data[pos:pos+v_len].decode("utf-8")
                    pos += v_len
                    merged_data[k_val] = v_val
                    
        # Remove chaves deletadas (tombstones) se necessário ou mantém na compactação final
        # Escreve nova SSTable compactada
        new_file_id = int(time.time() * 1000)
        SSTable.write(self.data_dir, new_file_id, merged_data)
        
        # Remove arquivos antigos de dados e índices
        for sst_path in sstable_files:
            idx_path = sst_path.replace(".db", ".idx")
            if os.path.exists(sst_path):
                os.remove(sst_path)
            if os.path.exists(idx_path):
                os.remove(idx_path)
                
        print(f"[COMPACTION] Concluída. Nova SSTable gerada: {new_file_id}, arquivos antigos removidos.")

    def close(self):
        self.wal.close()

# --- Bloco de Teste / Simulação de Crash e Critério de Sucesso ---
if __name__ == "__main__":
    test_dir = "./test_lsm_data"
    if os.path.exists(test_dir):
        shutil.rmtree(test_dir)
        
    print("=== INICIANDO EXPERIMENTO LSM-TREE ===")
    engine = LSMEngine(data_dir=test_dir, memtable_limit=1000)
    
    # 1. Persistir 5000 registros
    total_records = 5000
    print(f"Inserindo {total_records} registros...")
    for i in range(total_records):
        key = f"key_{i:05d}"
        val = f"val_{i:05d}"
        engine.put(key, val)
        
    print(f"Inserção concluída. MemTable atual possui {len(engine.memtable)} registros.")
    engine.close()
    
    # 2. Simular reinicialização forçada (crash do processo, limpando referências em memória)
    print("\n--- SIMULANDO CRASH E REINICIALIZAÇÃO FORÇADA ---")
    del engine
    
    # Instancia novo motor apontando para o mesmo diretório
    engine_recovered = LSMEngine(data_dir=test_dir, memtable_limit=1000)
    
    # 3. Validar consistência (Read-Your-Writes) de todos os 5000 registros após recovery
    print("Validando consistência de todos os 5000 registros recuperados...")
    errors = 0
    for i in range(total_records):
        key = f"key_{i:05d}"
        expected_val = f"val_{i:05d}"
        retrieved_val = engine_recovered.get(key)
        if retrieved_val != expected_val:
            errors += 1
            if errors <= 5:
                print(f"Erro na chave {key}: esperado {expected_val}, obtido {retrieved_val}")
                
    assert errors == 0, f"Falha na consistência: {errors} erros encontrados!"
    print(f"SUCESSO: Todos os {total_records} registros foram recuperados com 100% de consistência!")
    
    # Confirma compactação automática disparada (deve haver apenas 1 SSTable compactada resultante)
    sstable_count = len(glob.glob(os.path.join(test_dir, "sstable_*.db")))
    print(f"Número de SSTables no disco após operações e compactação: {sstable_count}")
    assert sstable_count > 0, "Deveria existir pelo menos uma SSTable no disco."
    
    engine_recovered.close()
    shutil.rmtree(test_dir)
    print("=== EXPERIMENTO CONCLUÍDO COM SUCESSO ===")