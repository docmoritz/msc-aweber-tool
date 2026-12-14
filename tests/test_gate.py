import httpx
import pytest
from app import gate


def _patch(monkeypatch, calls):
    def handler(req):
        calls.append(str(req.url))
        return httpx.Response(200, json={"subscribers": [{"email": "a@b.de", "tags": ["lc-lead", "grp-x"]}]})
    monkeypatch.setattr(gate, "_client", lambda: httpx.Client(transport=httpx.MockTransport(handler)))


def test_email_im_pfad_mit_at(monkeypatch):
    calls = []
    _patch(monkeypatch, calls)
    gate.bulk_tags("a+b@b.de", ["t"], [])
    assert "/subscribers/a%2Bb@b.de/tags/bulk" in calls[0]


def test_email_mit_pfadzeichen_abgelehnt(monkeypatch):
    calls = []
    _patch(monkeypatch, calls)
    for bad in ("a/x@b.de", "a?y@b.de", "a#@b.de", "..@b.de"):
        with pytest.raises(ValueError):
            gate.bulk_tags(bad, ["t"], [])
    assert calls == []


def test_grp_mit_pfadzeichen_abgelehnt(monkeypatch):
    calls = []
    _patch(monkeypatch, calls)
    for bad in ("grp-a/b", "grp-a?b", "grp-a#b", "grp-.."):
        with pytest.raises(ValueError):
            gate.action_cleanup(bad, {"dry_run": True})
    assert calls == []


def test_broadcast_nicht_numerisch_liefert_hinweis(monkeypatch):
    calls = []
    _patch(monkeypatch, calls)
    assert gate.get_broadcast_stats("abc") == {"_hinweis": "broadcast_not_found"}
    assert calls == []


def test_verteilung_mit_vorgeladener_liste_ohne_netz(monkeypatch):
    calls = []
    _patch(monkeypatch, calls)
    subs = [{"tags": ["lc-lead", "grp-x"]}]
    assert gate.get_lifecycle_distribution(subs)["lc-lead"] == 1
    assert gate.list_active_actions(subs)[0]["members"] == 1
    assert calls == []
