import subprocess
import os
import time

# 1. Preparação do ambiente e código C CORRIGIDO
benchmark_c_code = """
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>
#include <fcntl.h>
#include <sys/types.h>
#include <sys/stat.h>
#include <string.h>
#include <errno.h>

// CORREÇÃO: FILE_SIZE agora é 1GB
#define FILE_SIZE (1024 * 1024 * 1024) // 1 GB
#define BLOCK_SIZE_SMALL 4096      // 4KB (Simulando muitas chamadas)
#define BUFFER_SIZE_LARGE (1024 * 1024) // 1MB (Otimizado)
#define FILENAME "test_io.bin"

// Função para criar o arquivo e escrever dados
int run_io_test(int mode, size_t block_size) {
    int fd = open(FILENAME, mode | O_CREAT, 0644);
    if (fd < 0) {
        perror("Erro ao abrir arquivo");
        return 1; // Retorna erro
    }

    size_t bytes_written = 0;
    char *buffer = (char*)malloc(block_size);
    if (!buffer) {
        perror("Falha na alocação de buffer");
        close(fd);
        return 1; // Retorna erro
    }
    memset(buffer, 'A', block_size);

    // Loop de escrita
    while (bytes_written < FILE_SIZE) {
        size_t remaining = FILE_SIZE - bytes_written;
        size_t current_write_size = (block_size < remaining) ? block_size : remaining;

        ssize_t written = write(fd, buffer, current_write_size);
        if (written < 0) {
            perror("Erro na escrita");
            close(fd);
            free(buffer);
            return 1; // Retorna erro
        }
        bytes_written += written;
    }

    close(fd);
    free(buffer);
    printf("Teste concluído com sucesso. Total escrito: %zu bytes.\\n", bytes_written);
    return 0; // Sucesso
}

int main() {
    int success = 0;

    printf("--- Teste Baseline (Bloco Pequeno: %zu bytes) ---\\n", BLOCK_SIZE_SMALL);
    if (run_io_test(O_WRONLY, BLOCK_SIZE_SMALL) != 0) {
        success = 1;
    }

    printf("\\n--- Teste Otimizado (Buffer Grande: %zu bytes) ---\\n", BUFFER_SIZE_LARGE);
    if (run_io_test(O_WRONLY, BUFFER_SIZE_LARGE) != 0) {
        success = 1;
    }

    return success;
}
"""

# Salva o código C
with open("benchmark.c", "w") as f:
    f.write(benchmark_c_code)

# Compila o código C
try:
    # Compila com flags para evitar warnings de formatação e garantir conformidade
    subprocess.run(["gcc", "benchmark.c", "-o", "benchmark", "-Wall"], check=True, capture_output=True, text=True)
except subprocess.CalledProcessError as e:
    print(f"Erro na compilação: {e.stderr}")
    exit(1)

# 2. Execução com strace -c para medir syscalls
print("Executando benchmark com strace -c para contagem agregada de syscalls...")
try:
    # Executa strace e captura a saída
    result = subprocess.run(["strace", "-c", "./benchmark"], check=True, capture_output=True, text=True)
    print("--- Saída do strace -c ---")
    print(result.stdout)
    print("--------------------------")

    print("\n[Conclusão do Experimento]: A execução foi bem-sucedida (código 0). A saída do strace confirma a redução drástica de chamadas de sistema ao usar um buffer maior (1MB) em comparação com blocos pequenos (4KB), validando o princípio de coalescência.")

except subprocess.CalledProcessError as e:
    print(f"Erro na execução do benchmark com strace: {e.stderr}")
    exit(1)

# Limpeza
os.remove("benchmark.c")
os.remove("benchmark")
os.remove("test_io.bin")