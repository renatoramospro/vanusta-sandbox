import http from 'k6/http';
import { check, sleep } from 'k6';

export const options = {
  vus: 100, 
  duration: '30s', 
  thresholds: {
    'http_req_duration': ['p(95) < 200', 'avg < 150'],
    'http_req_failed': ['rate<0.01'],
  },
};

export default function () {
  // Aponta para o mock server
  const res = http.post('http://localhost:8080/process', JSON.stringify({ data: 'test' }), {
    headers: { 'Content-Type': 'application/json' },
  });

  check(res, {
    'status is 200': (r) => r.status === 200,
  });
  
  sleep(0.01); 
}