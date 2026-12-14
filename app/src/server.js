const { createApp, memoryStore, mongoStore } = require('./app');

const PORT = process.env.PORT || 3000;

async function main() {
  let store = memoryStore();
  if (process.env.MONGO_URL) {
    const { MongoClient } = require('mongodb');
    // retry until MongoDB is ready (useful with Docker Compose)
    for (let i = 1; i <= 10; i++) {
      try {
        const client = await MongoClient.connect(process.env.MONGO_URL);
        store = mongoStore(client.db(process.env.MONGO_DB || 'catsdogs'));
        console.log('Connected to MongoDB');
        break;
      } catch (e) {
        console.log(`MongoDB not ready (attempt ${i}): ${e.message}`);
        await new Promise((r) => setTimeout(r, 3000));
      }
    }
  }
  if (process.env.DB_USERNAME) {
    console.log(`DB user loaded from Secret: ${process.env.DB_USERNAME} (password hidden)`);
  }
  createApp(store).listen(PORT, () =>
    console.log(`Cats vs Dogs ${process.env.APP_VERSION || 'v1'} listening on port ${PORT} (storage: ${store.kind})`)
  );
}

main();
