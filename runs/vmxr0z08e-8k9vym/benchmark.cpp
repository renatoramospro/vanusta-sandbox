#include <iostream>
#include <vector>
#include <algorithm>
#include <chrono>
#include <random>

// O objetivo é medir a diferença de tempo entre um branch previsível e um aleatório.
// O custo da falha é (Tempo_Aleatorio - Tempo_Previsivel) / Numero_de_Falhas_Estimadas
int main() {
    const int N = 10000000;
    std::vector<int> data(N);
    for(int i=0; i<N; i++) data[i] = rand() % 2;

    // Cenário 1: Previsível (ordenado)
    std::sort(data.begin(), data.end());
    auto start1 = std::chrono::high_resolution_clock::now();
    long long sum1 = 0;
    for(int i=0; i<N; i++) if(data[i] > 0) sum1 += data[i];
    auto end1 = std::chrono::high_resolution_clock::now();

    // Cenário 2: Imprevisível (aleatório)
    std::random_shuffle(data.begin(), data.end());
    auto start2 = std::chrono::high_resolution_clock::now();
    long long sum2 = 0;
    for(int i=0; i<N; i++) if(data[i] > 0) sum2 += data[i];
    auto end2 = std::chrono::high_resolution_clock::now();

    auto dur1 = std::chrono::duration_cast<std::chrono::nanoseconds>(end1 - start1).count();
    auto dur2 = std::chrono::duration_cast<std::chrono::nanoseconds>(end2 - start2).count();

    std::cout << "Tempo Previsivel (ns): " << dur1 << std::endl;
    std::cout << "Tempo Aleatorio (ns): " << dur2 << std::endl;
    std::cout << "Diferenca (ns): " << (dur2 - dur1) << std::endl;
    
    return 0;
}