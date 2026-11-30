const assert = require('node:assert/strict');

const event = {
  event_id: 'fixture-001',
  recorded_at: '2025-01-15T12:00:00Z',
  reading: 42,
  unit: 'fixture_units',
};

async function send(body, authenticate = true) {
  const headers = {'Content-Type': 'application/json'};
  if (authenticate) headers['X-Export-Key'] = process.env.FIXTURE_WEBHOOK_KEY;
  return fetch('http://127.0.0.1:5678/webhook/lab-health-fixture', {
    method: 'POST',
    headers,
    body: JSON.stringify(body),
  });
}

async function expectResult(label, body, status, result) {
  const response = await send(body);
  assert.equal(response.status, status, label);
  assert.deepEqual(await response.json(), {result}, label);
  console.log(`${label}: HTTP ${status}, ${result}`);
}

async function check() {
  if (process.argv.includes('--restored')) {
    await expectResult('restored first reading', event, 200, 'duplicate');
    await expectResult('restored second reading', {...event, event_id: 'fixture-002', reading: 12}, 200, 'duplicate');
    await expectResult('restored third reading', {...event, event_id: 'fixture-003', reading: 67}, 200, 'duplicate');
    await expectResult('new reading after restore', {...event, event_id: 'fixture-004'}, 201, 'accepted');
    return;
  }

  const unauthenticated = await send(event, false);
  assert.ok([401, 403].includes(unauthenticated.status), 'Missing credential was not rejected');
  console.log(`missing key: HTTP ${unauthenticated.status}`);

  await expectResult('first reading', event, 201, 'accepted');
  await expectResult('second reading', {...event, event_id: 'fixture-002', reading: 12}, 201, 'accepted');
  await expectResult('third reading', {...event, event_id: 'fixture-003', reading: 67}, 201, 'accepted');
  await expectResult('same event again', event, 200, 'duplicate');
  await expectResult('changed reading with reused ID', {...event, reading: 43}, 409, 'conflict');

  const newEvent = {...event, event_id: 'fixture-004'};
  await expectResult('invalid date', {...newEvent, recorded_at: '2025-02-30T12:00:00Z'}, 400, 'invalid');
  await expectResult('numeric string', {...newEvent, reading: '42'}, 400, 'invalid');
  await expectResult('extra field', {...newEvent, extra: 'sample'}, 400, 'invalid');
}

check().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
