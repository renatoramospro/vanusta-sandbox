import subprocess
subprocess.run(["g++", "-O3", "benchmark.cpp", "-o", "benchmark"], check=True)
result = subprocess.run(["./benchmark"], capture_output=True, text=True)
print(result.stdout)