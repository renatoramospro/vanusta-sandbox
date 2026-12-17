import subprocess
import statistics

def run_benchmark(mode):
    # Código C++ inline para testar previsibilidade de branch
    # 'predictable': array ordenado (fácil para o branch predictor)
    # 'unpredictable': array aleatório (força mispredictions)
    code = f"""
    #include <vector>
    #include <algorithm>
    #include <iostream>
    int main() {{
        std::vector<int> data(1000000);
        for(int i=0; i<1000000; i++) data[i] = {'i % 2' if mode == 'predictable' else 'rand() % 2'};
        long long sum = 0;
        for(int i=0; i<1000000; i++) {{
            if(data[i] > 0) sum += data[i];
        }}
        return 0;
    }}
    """
    with open("test.cpp", "w") as f: f.write(code)
    subprocess.run(["g++", "-O3", "test.cpp", "-o", "test"], check=True)
    
    # Coleta ciclos e branches perdidos via perf
    cmd = ["perf", "stat", "-e", "cycles,branches,branch-misses", "./test"]
    result = subprocess.run(cmd, stderr=subprocess.PIPE, text=True)
    return result.stderr

print("--- Executando Benchmark ---")
print("Previsível:", run_benchmark("predictable"))
print("Aleatório:", run_benchmark("unpredictable"))