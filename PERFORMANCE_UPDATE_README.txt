AI Project Intelligence - Performance update

Files changed:
- app/database/repository.py
  Added get_project_by_external_id() with eager loading of analysis and proposals.
- app/services/freelancer_pipeline_service.py
  Reuses saved analysis when external project ID, title, description and budget are unchanged.
  Adds per-stage timings and per-project duration logs.
- app/ai/ollama_client.py
  Logs Ollama call duration; uses configurable keep_alive, num_ctx and num_thread.
- app/core/config.py
  Adds OLLAMA_NUM_THREADS=4, OLLAMA_NUM_CTX=4096, OLLAMA_KEEP_ALIVE=30m defaults.
- app/services/project_analyzer.py
  Reduces RAG context from 5 to 3 portfolio records, compacts context JSON and caps
  each portfolio description at 700 characters; lowers analysis output cap to 650 tokens.
- app/services/proposal_generator.py
  Lowers proposal output cap from 700 to 450 tokens.
- app/ai/embedding_service.py and app/rag/search_service.py
  Adds timing logs.

Important:
- Existing scoring weights and recommendation thresholds are unchanged.
- Email notification and approval-before-bidding behavior are unchanged.
- The first run on new projects still needs LLM analysis. Reuse helps when the same
  projects are encountered again while still eligible.
- CPU-only generation of 7 analyses plus 2 proposals may still exceed 60 seconds.
  Measure the new timings before changing model size or parallelism.

Apply:
1. Stop uvicorn with Ctrl+C.
2. Back up your current project folder.
3. Extract this ZIP over your project folder (do not replace your .env).
4. Keep your existing .env, local models and storage/qdrant directory.
5. Start the app again and run POST /api/v1/freelancer/process.
6. Check the response's "timings" object and terminal logs.

This archive intentionally excludes .env, virtualenv, model weights, Qdrant storage,
and Python bytecode caches.
