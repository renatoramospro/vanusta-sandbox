import http from 'k6/http';
import { check, sleep } from 'k6';

export const options = {
  // Ajuste para um teste mais curto e controlável no ambiente de POC, 
  // mas mantendo os thresholds revisados. 5000 tx/s por 15min requer infra externa.
  vus: 100, 
  duration: '30s', 
  thresholds: {
    // Critério revisado: p(95) <= 200ms e avg <= 150ms
    'http_req_duration': ['p(95) < 200', 'avg < 150'], 
    'http_req_failed': ['rate<0.01'],
  },
};

export default function () {
  // Aponta para o mock server rodando localmente
  const res = http.post('http://localhost:8080/process', JSON.stringify({ data: 'test' }), {
    headers: { 'Content-Type': 'application/json' },
  });

  check(res, {
    'status is 200': (r) => r.status === 200,
  });
  
  // Pequeno sleep para simular tempo de processamento entre requisições
  sleep(0.01); 
}