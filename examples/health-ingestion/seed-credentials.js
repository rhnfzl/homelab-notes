const {writeFileSync} = require('node:fs');

const credentials = [
  {
    id: 'LabHealthWriter1',
    name: 'Fixture PostgreSQL writer',
    type: 'postgres',
    data: {
      host: 'database',
      database: 'health_fixture',
      user: 'fixture_ingest',
      password: process.env.FIXTURE_WRITER_PASSWORD,
      port: 5432,
      ssl: 'disable',
    },
  },
  {
    id: 'LabHealthHeader1',
    name: 'Fixture webhook header',
    type: 'httpHeaderAuth',
    data: {
      name: 'X-Export-Key',
      value: process.env.FIXTURE_WEBHOOK_KEY,
    },
  },
];

writeFileSync('/home/node/.n8n/fixture-credentials.json', JSON.stringify(credentials), {mode: 0o600});
