import subprocess
import os

# Código C para medir latência usando RDTSCP
code = """
#include <stdio.h>
#include <stdint.h>
#include <x86intrin.h>

static inline uint64_t get_cycles() {
    unsigned int aux;
    return __rdtscp(&aux);
}

int main() {
    uint64_t start, end, total = 0;
    int iterations = 1000000;
    
    // Medição do overhead do loop
    start = get_cycles();
    for(int i = 0; i < iterations; i++) {
        asm volatile (""); 
    }
    end = get_cycles();
    uint64_t overhead = (end - start);

    // Medição da instrução NOP
    start = get_cycles();
    for(int i = 0; i < iterations; i++) {
        asm volatile ("nop");
    }
    end = get_cycles();
    uint64_t with_nop = (end - start);

    double avg_nop = (double)(with_nop - overhead) / iterations;
    printf("Latencia media NOP: %.2f ciclos\\n", avg_nop);
    return 0;
}
"""

with open("bench.c", "w") as f:
    f.write(code)

os.system("gcc -O0 bench.c -o bench")
result = subprocess.run(["./bench"], capture_output=True, text=True)
print(result.stdout)