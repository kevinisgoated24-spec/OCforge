import io
import urllib.error

from ocforge.fetch import http


class _Resp(io.BytesIO):
    def __init__(self, body: bytes, status: int = 200):
        super().__init__(body)
        self.status = status
        self.headers = {}

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()


def test_resume_416_on_complete_partial_restarts_download(tmp_path, monkeypatch):
    dest = tmp_path / "rel.zip"
    dest.write_bytes(b"stale-partial")
    seen = []

    def fake_open(url, *, headers=None, timeout=30):
        seen.append(dict(headers or {}))
        if headers:  # the Range request: the server says the range is unsatisfiable
            raise urllib.error.HTTPError(url, 416, "Range Not Satisfiable", {}, None)
        return _Resp(b"fresh-full-file")

    monkeypatch.setattr(http, "open_url", fake_open)
    assert http.download("https://example.invalid/rel.zip", dest) == dest
    assert dest.read_bytes() == b"fresh-full-file"
    assert seen[0] == {"Range": "bytes=13-"} and seen[1] == {}


def test_other_http_errors_still_raise(tmp_path, monkeypatch):
    import pytest

    dest = tmp_path / "rel.zip"
    dest.write_bytes(b"partial")

    def fake_open(url, *, headers=None, timeout=30):
        raise urllib.error.HTTPError(url, 404, "Not Found", {}, None)

    monkeypatch.setattr(http, "open_url", fake_open)
    with pytest.raises(urllib.error.HTTPError):
        http.download("https://example.invalid/rel.zip", dest)
    assert dest.read_bytes() == b"partial"
