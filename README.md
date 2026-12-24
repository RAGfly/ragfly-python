# RAGfly Python SDK

Official Python client for [RAGfly](https://ragfly.ai). It speaks the English REST `/v1` contract.

> Using TypeScript/JavaScript? See the [TypeScript SDK](https://github.com/RAGfly/ragfly-typescript) (`npm install @ragfly/sdk`) — same surface.

## Install

```bash
pip install ragfly
```

## Quick start

```python
from ragfly import RAGfly

client = RAGfly(api_key="rf_...")

# RAG end to end (a long answer returns status "IN_PROGRESS": see get_answer below)
resp = client.ask("What are the Q1 sales figures?")
print(resp.status, resp.answer)

# Retrieval only
results = client.search("maintenance contracts", limit=5)
for doc in results.documents:
    print(doc.name, doc.max_similarity)
```

`ask` waits up to about 25 seconds. A longer answer comes back with `status="IN_PROGRESS"`, its `conversation_id` and an empty `answer`; poll `get_answer(conversation_id)` every few seconds until `status` is `COMPLETED` (or `FAILED`). The question is charged once.

## Operations

Everything the RAGfly application lets your user do is available as an operation, with the same permissions and audit as the web app.

```python
ops = client.list_operations()["operations"]              # what this key can run
schema = client.get_operation("document_types.update")    # input_schema / output_schema

client.run_operation("document_types.update", {"code": "TDOC_...", "name": "Invoices"})

# write_confirm operations (deletes, reverts, resets) need confirm=True
preview = client.run_operation("document_types.delete", {"code": "TDOC_..."})
assert preview["executed"] is False
client.run_operation("document_types.delete", {"code": "TDOC_..."}, confirm=True)
```

Errors raise `RAGflyError` with `status_code`, the public `code` (`NOT_FOUND`, `VALIDATION_ERROR`, …) and `details`.

## API keys

Create an API key from [app.ragfly.ai](https://app.ragfly.ai) → API Keys. A key only works on `/v1`; creating or revoking keys needs a signed-in person.

## Methods

| Area | Methods |
|------|---------|
| Session and documents | `session`, `set_active_workspace`, `unset_active_workspace`, `set_active_area`, `list_areas`, `list_locations`, `list_documents`, `get_document`, `document_edges`, `search`, `search_filtered`, `ingest_public_url`, `public_url_ingestion_status` |
| Collections | `list_collections`, `get_collection`, `refresh_collection`, `save_collection`, `compose_collections`, `read_collection`, `save_search_as_collection`, `create_collection_from_references`, `create_collection_from_answer` |
| Queue, catalog, skills | `queue`, `list_runs`, `catalog`, `list_document_types`, `list_characteristics`, `get_function`, `list_skills`, `get_skill`, `run_skill` |
| Answers and agents | `ask`, `get_answer`, `get_answering_guide`, `list_destinations`, `agent_context`, `run_agent_tool` |
| Organization | `get_organization`, `update_organization`, `draft_organization` |
| Usage, conversations, processes | `get_usage`, `list_conversations`, `delete_conversation`, `list_processes`, `get_process`, `update_process` |
| Operations | `list_operations`, `get_operation`, `run_operation` |

## Links

- Full reference (every method, parameter and error): https://ragfly.ai/build/sdk
- Docs: https://api.ragfly.ai/docs
- Site: https://ragfly.ai
