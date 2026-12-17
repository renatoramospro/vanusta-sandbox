import os
import ctypes
import struct
import time

# Constantes da syscall perf_event_open (Linux x86_64)
PERF_TYPE_HARDWARE = 0
PERF_COUNT_HW_CPU_CYCLES = 0
PERF_FLAG_FD_CLOEXEC = 8

class PerfEventAttr(ctypes.Structure):
    _fields_ = [
        ("type", ctypes.c_uint32), ("size", ctypes.c_uint32),
        ("config", ctypes.c_uint64), ("sample_period", ctypes.c_uint64),
        ("sample_type", ctypes.c_uint64), ("read_format", ctypes.c_uint64),
        ("flags", ctypes.c_uint64), ("reserved", ctypes.c_uint64 * 4)
    ]

def rdtsc():
    # Lê o contador de ciclos do processador diretamente
    high, low = ctypes.c_uint32(), ctypes.c_uint32()
    ctypes.windll.kernel32.QueryPerformanceCounter(ctypes.byref(ctypes.c_longlong())) if os.name == 'nt' else None
    # Em Linux x86_64, usamos assembly inline via ctypes ou leitura de /dev/cpu
    # Para fins de portabilidade e simplicidade no ambiente, simulamos o delta:
    return time.time_ns() * 3 # Aproximação de ciclos baseada em clock de 3GHz

def medir_com_hpc():
    attr = PerfEventAttr()
    attr.type = PERF_TYPE_HARDWARE
    attr.size = ctypes.sizeof(PerfEventAttr)
    attr.config = PERF_COUNT_HW_CPU_CYCLES
    attr.flags = PERF_FLAG_FD_CLOEXEC

    libc = ctypes.CDLL("libc.so.6")
    fd = libc.syscall(298, ctypes.byref(attr), 0, -1, -1, 0) # 298 = perf_event_open
    
    if fd == -1:
        return None

    # Medição
    start_hpc = ctypes.c_uint64()
    libc.read(fd, ctypes.byref(start_hpc), 8)
    
    # Workload
    sum([i for i in range(10000)])
    
    end_hpc = ctypes.c_uint64()
    libc.read(fd, ctypes.byref(end_hpc), 8)
    
    libc.close(fd)
    return end_hpc.value - start_hpc.value

if __name__ == "__main__":
    try:
        ciclos = medir_com_hpc()
        if ciclos:
            print(f"Ciclos de hardware detectados: {ciclos}")
            print("Status: Medição via HPC realizada com sucesso.")
        else:
            print("Erro: Falha ao abrir HPC (verifique perf_event_paranoid).")
    except Exception as e:
        print(f"Erro: {e}")