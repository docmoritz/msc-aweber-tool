import httpx
from app import gate


def _patch(monkeypatch, calls):
    def handler(req):
        calls.append(str(req.url))
        return httpx.Response(200, json={"subscribers": [{"email": "a@b.de", "tags": ["lc-lead", "grp-x"]}]})
    monkeypatch.setattr(gate, "_client", lambda: httpx.Client(transport=httpx.MockTransport(handler)))


def test_email_wird_im_pfad_maskiert(monkeypatch):
    calls = []
    _patch(monkeypatch, calls)
    gate.bulk_tags("a/../x?y@b.de", ["t"], [])
    assert "/subscribers/a%2F..%2Fx%3Fy%40b.de/tags/bulk" in calls[0]


def test_grp_im_pfad_maskiert(monkeypatch):
    calls = []
    _patch(monkeypatch, calls)
    gate.action_cleanup("grp-a/b", {"dry_run": True})
    assert "/actions/grp-a%2Fb/cleanup" in calls[0]


def test_verteilung_mit_vorgeladener_liste_ohne_netz(monkeypatch):
    calls = []
    _patch(monkeypatch, calls)
    subs = [{"tags": ["lc-lead", "grp-x"]}]
    assert gate.get_lifecycle_distribution(subs)["lc-lead"] == 1
    assert gate.list_active_actions(subs)[0]["members"] == 1
    assert calls == []
