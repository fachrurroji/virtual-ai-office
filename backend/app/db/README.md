# PostgreSQL persistence roadmap

The MVP runtime uses `InMemoryStore` so the application can run immediately after install. The models and API boundaries are already shaped for moving persistence here:

- projects
- channels
- agents, with API keys stored server-side only
- messages
- memory_items with pgvector embeddings

Enable `CREATE EXTENSION IF NOT EXISTS vector` before creating the memory embedding table.
