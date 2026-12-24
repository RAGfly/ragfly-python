# Changelog

## 1.2.0 — 2026-12-24

- New `create_collection_from_answer(conversation_id, message_id, name=, collection_type=)`: saves the exact fragments behind an answer that offered a collection, without searching again (`POST /v1/collections/from-answer`). `get_answer()` returns the `message_id`. Repeating the call returns the same collection with `reused: True`. An answer with no saved selection raises `RAGflyError` (404).
- New `create_collection_from_references(references, name=, collection_type=)`: saves the documents, and optionally the chunks, you list (`POST /v1/collections/from-references`).
- `read_collection()` accepts `resolution="references"` and `page`.

## 1.1.0 — 2026-12-06

- `get_answering_guide()` accepts `workspace_code`: the guide of one workspace, yours or of a published corpus. Omitted, it is still your active workspace. Requires a RAGfly Cloud that serves the parameter; an older one ignores it.

## 1.0.1 — 2026-12-05

- `search()` and `search_filtered()` no longer drop the fields they do not name. `SearchResult.answering_guide_reminder` carries the reminder of a country corpus, and `SearchResult.extra` the rest of the response (`destination`, `coverage`, `validity_period`, `candidate_overview`). `Document.extra` carries the rest of each document, including `validity` (whether it applies on the searched date, e.g. `NOT_VALID` with `not_valid_reason`) and `original_rerank_score`. `Chunk.open_url` opens the original at that chunk. All default to empty: existing code keeps working.

## 1.0.0 — 2026-12-05

- First stable release: from here on, a breaking change to the public methods only ships in a new major version.
- New `ingest_public_url(url, idempotency_key, workspace_code=None)`: downloads and ingests one HTTPS document that anyone can open without credentials (`POST /v1/documents/public-url`). The key travels in the `Idempotency-Key` header; repeating it returns the same ingestion. Not refreshed automatically: send a new key to refresh. Needs document upload permission.
- New `public_url_ingestion_status(process_code)`: status of an earlier ingestion, without fetching again (`GET /v1/documents/public-url/{process_code}`).
- New `save_search_as_collection(query, max_documents=, name=, collection_type=, collection_id=, filter=, location_code=)`: runs a search again and keeps its candidates as a new collection (`POST /v1/collections/from-search`).
- `tests/parity_cases.json` is again an identical copy of the backend baseline.

## 0.8.0 — 2026-12-05

- New `get_answering_guide(module=None, country=None)`: how to answer from a corpus with your own model after `search` — the rules of the application that owns it, then a check to run on every draft against the results, with a second search when something is missing. Read it once before your first answer. Requires a RAGfly Cloud that serves `GET /v1/answering-guide`. Searches on a country corpus also bring `answering_guide_reminder`.
- `ask()` returns `status`: `COMPLETED`, or `IN_PROGRESS` when the answer takes longer than about 25 seconds (`answer` is then empty). The server finishes it anyway.
- New `get_answer(conversation_id)`: the answer to the last question of a conversation (`COMPLETED`, `IN_PROGRESS`, `FAILED` or `NO_QUESTION`), without new quota. Requires a RAGfly Cloud that serves `GET /v1/conversations/{id}/answer`.
- `search()` and `ask()` accept `destination` to read a published corpus instead of your own documents, e.g. `destination={"module": "regulation", "country": "CL"}` (optional `workspace_code`, `area_code`). An `ask` conversation is bound to its destination. Usage stays in your organization. Errors: `PUBLIC_READ_DISABLED` (403), `DESTINATION_NOT_FOUND` (404), `INVALID_DESTINATION` (400), `CONVERSATION_DESTINATION_MISMATCH` (409).
- New `list_destinations()`: published corpora, their regulatory areas, and whether reading them is enabled for your organization. Requires a RAGfly Cloud that serves `GET /v1/destinations`.

## 0.7.0 — 2026-10-23

- New `unset_active_workspace()`: releases the workspace focus of a flexible key (`DELETE /v1/session/active-workspace`), the same as `set_active_workspace(None)`. A fixed-workspace key cannot release its workspace. Requires a RAGfly Cloud that serves that route.

## 0.6.0 — 2026-10-12

Vocabulary update: the credential's entity is now a **workspace** and a working space is now a **collection**. There are no aliases: the old names are removed.

- Renamed: `set_active_entity` -> `set_active_workspace(workspace_code)`; `list_spaces` -> `list_collections`; `get_space` -> `get_collection`; `refresh_space` -> `refresh_collection`; `promote_space` -> `save_collection`; `compose_spaces` -> `compose_collections`; `read_space` -> `read_collection`.
- Renamed parameters: `entity_code` -> `workspace_code`; `space_id` -> `collection_id` (also on `search`, `search_filtered`, `run_skill`); `space_id_a` / `space_id_b` -> `collection_id_a` / `collection_id_b`; `space_type` -> `collection_type` (`TEMPORARY` by default, `SAVED` for a saved collection; formerly `AREA` / `SPACE`); `entity_description` / `entity_system_prompt` -> `workspace_description` / `workspace_system_prompt`.
- REST routes called: `POST /v1/session/active-workspace`, `/v1/collections`, `/v1/collections/{id}`, `/v1/collections/compose`, `/v1/collections/{id}/read`, `/v1/collections/{id}/refresh` and `/v1/collections/{id}/save`.
- Responses keep the server's field names: `active_workspace`, `available_workspaces`, `collections[]`, `collection_id`, `scope` `WORKSPACE`.
- Requires a RAGfly Cloud that serves the new `/v1` vocabulary.

## 0.5.0 — 2026-10-08

- New `set_active_area(area_code)` (pass `None` to release the area focus and keep the entity), `list_areas()` and `list_locations()` with `entity_code`, `parent_code`, `query`, `limit` and `cursor` paging.
- `location_code` narrows `list_documents`, `search`, `search_filtered` and `ask` to one visible folder subtree, for that request only.

## 0.4.0 — 2026-10-07

- `ask(..., mode="help")` answers questions about RAGfly itself (how to use or integrate it), without links to web screens. `mode` is only sent when given.
- `search(..., space_id=...)` limits a search to one working space.
- New `search_filtered(query, filter=...)`, `list_document_types()` and `list_characteristics()` for the structured `filter` of `/v1/documents/search`.

## 0.3.0

- Talks only to the English REST `/v1` contract. An API key no longer reaches internal routes, so 0.2.0 stops working with API keys.
- One method per `/v1` route, plus `list_operations`, `get_operation` and `run_operation` for every operation of the RAGfly application.
- English models: `Document(code, name, summary, …)`, `Chunk(text, page, extra)`, `SearchResult(total_documents, …)`, `AskResponse(answer, conversation_id, extra)`.
- `RAGflyError` carries the public `code` and `details`.
- Removed: `ask(stream=True)` (`/v1/ask` returns the full answer), the client-side code translator and the Spanish `estado` alias.
- Every request sends `X-RAGfly-Client: sdk-python`.
