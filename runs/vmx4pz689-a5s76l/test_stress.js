import http from 'k6/http';
import { check, sleep } from 'k6';

// Configuração de estresse: 5000 tx/s é muito alto para um POC local,
// ajustamos para um valor alto, mas executável, para demonstrar a métrica.
export const options = {
  vus: 100, // Número de usuários virtuais
  duration: '30s', // Duração do teste
  thresholds: {
    // Critério revisado: Latência média <= 150ms e 95º percentil <= 200ms
    'http_req_duration': ['p(95) < 200', 'avg < 150'],
    'http_req_failed': ['rate<0.01'], // Taxa de falha < 1%
  },
};

export default function () {
  // Simula a transação crítica (POST ao endpoint /process)
  const res = http.post('http://localhost:8080/process', JSON.stringify({ data: 'test' }), {
    headers: { 'Content-Type': 'application/json' },
  });

  check(res, {
    'status is 200': (r) => r.status === 200,
  });
  
  // Pequeno sleep para evitar saturação imediata, mas mantendo a taxa alta
  sleep(0.01); 
}