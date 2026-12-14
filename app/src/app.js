// Cats vs Dogs voting application.
// Votes are kept in MongoDB when MONGO_URL is set (Docker Compose),
// otherwise in memory (Kubernetes demo).
const express = require('express');
const client = require('prom-client');

const APP_VERSION = process.env.APP_VERSION || 'v1';
const APP_TITLE = process.env.APP_TITLE || 'Cats vs Dogs';
const APP_COLOR = process.env.APP_COLOR || '#4f46e5';

// ---------- Prometheus metrics ----------
const register = new client.Registry();
client.collectDefaultMetrics({ register });
const httpRequests = new client.Counter({
  name: 'http_requests_total',
  help: 'Total HTTP requests',
  labelNames: ['method', 'route', 'status'],
  registers: [register],
});
const votesTotal = new client.Counter({
  name: 'catsdogs_votes_total',
  help: 'Total votes cast',
  labelNames: ['animal'],
  registers: [register],
});

// ---------- Storage ----------
function memoryStore() {
  const votes = { cats: 0, dogs: 0 };
  return {
    kind: 'memory',
    async vote(animal) { votes[animal] += 1; },
    async results() { return { ...votes }; },
    async reset() { votes.cats = 0; votes.dogs = 0; },
  };
}

function mongoStore(db) {
  const col = db.collection('votes');
  return {
    kind: 'mongodb',
    async vote(animal) {
      await col.updateOne({ _id: animal }, { $inc: { count: 1 } }, { upsert: true });
    },
    async results() {
      const out = { cats: 0, dogs: 0 };
      for (const d of await col.find().toArray()) out[d._id] = d.count;
      return out;
    },
    async reset() { await col.deleteMany({}); },
  };
}

function createApp(store = memoryStore()) {
  const app = express();
  app.use(express.json());

  app.use((req, res, next) => {
    res.on('finish', () => {
      httpRequests.inc({ method: req.method, route: req.route ? req.route.path : req.path, status: res.statusCode });
    });
    next();
  });

  app.get('/', async (req, res) => {
    const r = await store.results();
    res.send(`<!DOCTYPE html>
<html><head><title>${APP_TITLE}</title>
<style>
 body{font-family:Segoe UI,Arial,sans-serif;text-align:center;background:#f4f4f8;margin:0;padding:40px}
 h1{color:${APP_COLOR}} .card{display:inline-block;background:#fff;border-radius:12px;padding:24px 40px;margin:12px;box-shadow:0 2px 8px #0002}
 button{font-size:20px;padding:10px 26px;border:0;border-radius:8px;background:${APP_COLOR};color:#fff;cursor:pointer}
 .count{font-size:40px;font-weight:bold;margin:10px} .meta{color:#555;margin-top:24px}
</style></head><body>
<h1>${APP_TITLE}</h1>
<div class="card"><div style="font-size:60px">🐱</div><div class="count" id="cats">${r.cats}</div>
<form method="post" action="/vote/cats"><button>Vote Cats</button></form></div>
<div class="card"><div style="font-size:60px">🐶</div><div class="count" id="dogs">${r.dogs}</div>
<form method="post" action="/vote/dogs"><button>Vote Dogs</button></form></div>
<div class="meta">Version: <b>${APP_VERSION}</b> | Pod/Host: <b>${require('os').hostname()}</b> | Storage: <b>${store.kind}</b></div>
<p style="margin-top:30px;color:#888">Made with love by the DevOps team - vote for your favourite pet!</p>
</body></html>`);
  });

  app.post('/vote/:animal', async (req, res) => {
    const { animal } = req.params;
    if (!['cats', 'dogs'].includes(animal)) return res.status(400).json({ error: 'vote cats or dogs' });
    await store.vote(animal);
    votesTotal.inc({ animal });
    if (req.is('application/json') || req.headers.accept === 'application/json') {
      return res.json(await store.results());
    }
    res.redirect('/');
  });

  app.get('/api/results', async (req, res) => res.json(await store.results()));
  app.get('/health', (req, res) => res.json({ status: 'UP', version: APP_VERSION }));
  app.get('/version', (req, res) => res.json({ version: APP_VERSION }));
  app.get('/metrics', async (req, res) => {
    res.set('Content-Type', register.contentType);
    res.end(await register.metrics());
  });

  return app;
}

module.exports = { createApp, memoryStore, mongoStore };
