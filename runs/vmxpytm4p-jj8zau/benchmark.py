import subprocess
import os

code = """
#define _GNU_SOURCE
#include <stdio.h>
#include <stdint.h>
#include <x86intrin.h>
#include <sched.h>
#include <math.h>
#include <stdlib.h>

static inline uint64_t get_cycles() {
    unsigned int aux;
    return __rdtscp(&aux);
}

void measure(const char* label, int use_clflush) {
    cpu_set_t cpuset;
    CPU_ZERO(&cpuset);
    CPU_SET(0, &cpuset);
    sched_setaffinity(0, sizeof(cpu_set_t), &cpuset);

    int iterations = 1000;
    double samples[100];
    volatile uint64_t *buffer = aligned_alloc(64, 64);
    *buffer = 0xDEADBEEF;

    // Warm-up
    for(int i=0; i<10000; i++) asm volatile("add $1, %%rax" ::: "rax");

    for(int s=0; s<100; s++) {
        if(use_clflush) _mm_clflush((void*)buffer);
        
        uint64_t start = get_cycles();
        // Encadeamento de dependência: a instrução depende do resultado anterior
        for(int i=0; i<iterations; i++) {
            if(use_clflush) {
                asm volatile("mov (%0), %%rax" : : "r"(buffer) : "rax");
            } else {
                asm volatile("add $1, %%rax" : : : "rax");
            }
        }
        uint64_t end = get_cycles();
        
        samples[s] = (double)(end - start) / iterations;
    }

    double sum = 0, sq_sum = 0;
    for(int i=0; i<100; i++) { sum += samples[i]; sq_sum += samples[i]*samples[i]; }
    double mean = sum / 100;
    double stddev = sqrt((sq_sum / 100) - (mean * mean));

    printf("%-10s | %8.2f | %8.2f | %d\\n", label, mean, stddev, 100);
    free((void*)buffer);
}

int main() {
    printf("%-10s | %8s | %8s | %s\\n", "Scenario", "Mean", "StdDev", "Samples");
    printf("--------------------------------------------\\n");
    measure("Hit (Add)", 0);
    measure("Miss (Load)", 1);
    return 0;
}
"""

with open("bench.c", "w") as f:
    f.write(code)

os.system("gcc -O0 bench.c -o bench -lm")
result = subprocess.run(["./bench"], capture_output=True, text=True)
print(result.stdout)