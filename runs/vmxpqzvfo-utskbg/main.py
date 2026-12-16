import subprocess
import time

# Código C para medir ciclos com serialização (RDTSCP)
c_code = """
#include <stdio.h>
#include <stdint.h>
#include <x86intrin.h>

uint64_t measure_work() {
    unsigned int aux;
    uint64_t start, end;
    
    // Serialização: impede que a CPU execute instruções fora da ordem
    start = __rdtscp(&aux);
    
    // Carga de trabalho simulada
    for(volatile int i = 0; i < 1000000; i++);
    
    end = __rdtscp(&aux);
    return end - start;
}

int main() {
    printf("%lu\\n", measure_work());
    return 0;
}
"""

with open("bench.c", "w") as f:
    f.write(c_code)

subprocess.run(["gcc", "-O2", "bench.c", "-o", "bench"], check=True)
result = subprocess.run(["./bench"], capture_output=True, text=True)
print(f"Ciclos medidos: {result.stdout.strip()}")