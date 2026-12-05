"""Public URL ingestion: the idempotency key travels in the `Idempotency-Key` header, not in the body."""
import json

import httpx

from ragfly import RAGfly


def test_the_idempotency_key_goes_in_the_header_and_the_deprecated_flag_only_when_set():
    seen = []

    def handler(request):
        seen.append(request)
        return httpx.Response(202, json={"process_code": "P-1", "status": "PENDING", "is_public": True,
                                         "refresh": "client", "idempotent": False})

    with RAGfly(api_key="rf_test", base_url="https://example.test", transport=httpx.MockTransport(handler)) as c:
        out = c.ingest_public_url("https://docs.example.com/a.pdf", "key-1")
    [request] = seen
    assert request.headers["Idempotency-Key"] == "key-1"
    assert json.loads(request.content) == {"url": "https://docs.example.com/a.pdf"}
    assert out["process_code"] == "P-1"
