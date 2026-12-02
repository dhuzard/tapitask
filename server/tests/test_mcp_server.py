"""update_item tool: field whitelist, never forwards completion state."""
import json

import mcp_server

LIST_ID = "00000000-0000-0000-0000-000000000001"
ITEM_ID = "00000000-0000-0000-0000-000000000002"


def call(name, **arguments):
    msg = {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
           "params": {"name": name, "arguments": arguments}}
    return mcp_server.handle_line(json.dumps(msg))


def test_update_item_is_listed():
    names = [t["name"] for t in mcp_server.TOOLS]
    assert "update_item" in names


def test_update_item_forwards_only_whitelisted_fields(monkeypatch):
    seen = {}
    def fake(method, path, body=None):
        seen.update(method=method, path=path, body=body)
        return "[]"
    monkeypatch.setattr(mcp_server, "_api", fake)
    resp = call("update_item", list_id=LIST_ID, item_id=ITEM_ID, label="New", notes="n",
                recurrence="weekly")
    assert "result" in resp
    assert seen["method"] == "PATCH" and seen["path"] == f"/lists/{LIST_ID}/items/{ITEM_ID}"
    assert seen["body"] == {"label": "New", "notes": "n", "recurrence": "weekly"}


def test_update_item_without_fields_is_rejected(monkeypatch):
    monkeypatch.setattr(mcp_server, "_api", lambda *a, **k: (_ for _ in ()).throw(AssertionError("no call")))
    resp = call("update_item", list_id=LIST_ID, item_id=ITEM_ID)
    assert resp["error"]["code"] == -32602
    assert "at least one" in resp["error"]["message"]


def test_update_item_rejects_non_uuid_path_values(monkeypatch):
    monkeypatch.setattr(mcp_server, "_api", lambda *a, **k: (_ for _ in ()).throw(AssertionError("no call")))
    for fields in ({"list_id": "../other", "item_id": ITEM_ID},
                   {"list_id": LIST_ID, "item_id": "../other"}):
        resp = call("update_item", label="New", **fields)
        assert resp["error"]["code"] == -32602


def test_stats_count_unfiltered_active_items(monkeypatch):
    seen = []

    def fake(method, path, body=None):
        seen.append((method, path))
        return json.dumps([{"done": False}, {"done": True}, {"done": False}])

    monkeypatch.setattr(mcp_server, "_api", fake)
    resp = call("get_list_stats", list_id=LIST_ID)
    assert json.loads(resp["result"]["content"][0]["text"]) == {
        "list_id": LIST_ID, "total": 3, "completed": 1, "outstanding": 2,
    }
    assert seen == [("GET", f"/lists/{LIST_ID}/items")]


def test_invalid_agent_arguments_never_reach_api(monkeypatch):
    monkeypatch.setattr(mcp_server, "_api", lambda *a, **k: (_ for _ in ()).throw(AssertionError("no API call")))
    cases = [
        ("list_lists", {"unexpected": True}),
        ("get_list", {"list_id": LIST_ID, "unchecked_only": "true"}),
        ("add_items", {"list_id": LIST_ID, "text": 5}),
        ("check_item", {"list_id": LIST_ID, "item_id": ITEM_ID, "done": 1}),
        ("update_item", {"list_id": LIST_ID, "item_id": ITEM_ID, "label": "New", "done": True}),
        ("update_item", {"list_id": LIST_ID, "item_id": ITEM_ID, "due_date": "2030-01-01"}),
        ("get_list_stats", {"list_id": LIST_ID, "unchecked_only": True}),
    ]
    for name, args in cases:
        message = {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                   "params": {"name": name, "arguments": args}}
        reply = mcp_server.handle_line(json.dumps(message))
        assert reply["error"]["code"] == -32602, (name, reply)


def test_stats_rejects_unusable_api_response_as_tool_error(monkeypatch):
    for payload in ('not-json', '{}', '[{"done": "false"}]'):
        monkeypatch.setattr(mcp_server, "_api", lambda *a, **k: payload)
        reply = call("get_list_stats", list_id=LIST_ID)
        assert reply["result"]["isError"] is True
