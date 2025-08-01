import http from 'k6/http';
import { check, sleep } from 'k6';

export let options = {
  stages: [
    { duration: '2m', target: 100 },
    { duration: '5m', target: 100 },
    { duration: '2m', target: 0 },
  ],
  thresholds: {
    http_req_duration: ['p(95)<45000'],
    http_req_failed: ['rate<0.01'],
  },
};

export default function() {
  const payload = JSON.stringify({
    url: 'https://test.example.com',
    priority: 'standard'
  });

  const response = http.post('https://api.analyzer.example.com/api/v1/analysis', payload, {
    headers: {
      'Content-Type': 'application/json',
      'Authorization': 'Bearer ' + __ENV.API_TOKEN,
    },
  });

  check(response, {
    'status is 202': (r) => r.status === 202,
  });

  sleep(1);
}
