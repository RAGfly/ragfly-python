"""`destination` reads a published corpus: the SDK sends it as given and omits it when absent."""
import json

import httpx

from ragfly import RAGfly


def _client(calls, reply):
    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(request)
        return httpx.Response(200, json=reply)
    return RAGfly(api_key="rf_test", base_url="https://example.test", transport=httpx.MockTransport(handler))


def test_search_sends_destination():
    calls: list = []
    destino = {"module": "regulation", "country": "CL", "workspace_code": "W1", "area_code": "A1"}
    _client(calls, {"documents": []}).search("board meetings", destination=destino)
    assert calls[0].url.path == "/v1/documents/search"
    assert json.loads(calls[0].content)["destination"] == destino


def test_ask_sends_destination_only_when_given():
    calls: list = []
    sdk = _client(calls, {"answer": "A", "conversation_id": 1})
    sdk.ask("Which rule applies?", destination={"module": "regulation", "country": "CL"})
    sdk.ask("Which rule applies?")
    assert json.loads(calls[0].content)["destination"] == {"module": "regulation", "country": "CL"}
    assert "destination" not in json.loads(calls[1].content)


_REPLY = {
    "documents": [{
        "code": "D1", "name": "NCG 30", "rrf_score": 0.5, "fs": None,
        "validity": {"status": "VALID", "valid_from": "1989-11-10"}, "original_rerank_score": 0.9,
        "chunks": [{"text": "t", "page": 2, "open_url": "https://x.test/d#page=2",
                    "extra": {"chunk_number": 3, "similarity": 0.8}}],
    }],
    "total_documents": 1, "total_chunks": 1, "duration_ms": 12.0,
    "destination": {"module": "regulation", "country": "CL"},
    "coverage": {"from": "1980-01-01"}, "validity_period": {"on": "2026-12-05"},
    "candidate_overview": {"total": 7},
    "answering_guide_reminder": "Read get_answering_guide once.",
}


def test_search_keeps_the_fields_it_does_not_name():
    result = _client([], _REPLY).search("notice", destination={"module": "regulation", "country": "CL"})
    assert result.answering_guide_reminder == "Read get_answering_guide once."
    assert result.extra == {
        "destination": {"module": "regulation", "country": "CL"}, "coverage": {"from": "1980-01-01"},
        "validity_period": {"on": "2026-12-05"}, "candidate_overview": {"total": 7},
    }
    document = result.documents[0]
    assert document.extra == {"validity": {"status": "VALID", "valid_from": "1989-11-10"}, "original_rerank_score": 0.9}
    assert document.chunks[0].open_url == "https://x.test/d#page=2"
    assert document.chunks[0].extra == {"chunk_number": 3, "similarity": 0.8}


def test_search_without_those_fields_leaves_them_empty():
    result = _client([], {"documents": [{"code": "D1", "chunks": [{"text": "t"}]}]}).search("notice")
    assert result.answering_guide_reminder is None and result.extra == {}
    assert result.documents[0].extra == {} and result.documents[0].chunks[0].open_url is None
