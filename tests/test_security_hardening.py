import http.client
import io
import pytest
import urllib.parse
from picklescan.scanner import _http_get, scan_pickle_bytes


class MockHTTPResponse:
    def __init__(self, status, headers=None, data=b""):
        self.status = status
        self.headers = headers or {}
        self.data = data
        self.reason = "Mock Reason"

    def read(self):
        return self.data


class MockHTTPSConnection:
    def __init__(self, host, timeout=None):
        self.host = host
        self.timeout = timeout
        self.response = None

    def request(self, method, path, body=None, headers=None):
        pass

    def getresponse(self):
        return self.response

    def close(self):
        pass


def test_http_get_redirection_limit(monkeypatch):
    redirections = []

    def mock_request(self, method, path, body=None, headers=None):
        redirections.append(path)
        self.response = MockHTTPResponse(302, {"Location": f"https://localhost/redirect_{len(redirections)}"})

    monkeypatch.setattr(http.client, "HTTPSConnection", MockHTTPSConnection)
    monkeypatch.setattr(MockHTTPSConnection, "request", mock_request)

    with pytest.raises(RuntimeError, match="Max redirections exceeded"):
        _http_get("https://localhost/start")

    assert len(redirections) == 6  # 1 initial + 5 redirects


def test_http_get_enforce_https():
    with pytest.raises(RuntimeError, match="Enforcing HTTPS"):
        _http_get("http://localhost/unsafe")


def test_http_get_relative_redirect(monkeypatch):
    calls = []

    def mock_request(self, method, path, body=None, headers=None):
        calls.append(path)
        if path == "/start":
            self.response = MockHTTPResponse(302, {"Location": "/relative"})
        else:
            self.response = MockHTTPResponse(200, data=b"success")

    monkeypatch.setattr(http.client, "HTTPSConnection", MockHTTPSConnection)
    monkeypatch.setattr(MockHTTPSConnection, "request", mock_request)

    assert _http_get("https://localhost/start") == b"success"
    assert "/relative" in [urllib.parse.urlparse(c).path for c in calls]


@pytest.mark.parametrize("status", [301, 303, 307, 308])
def test_http_get_redirect_codes(monkeypatch, status):
    def mock_request(self, method, path, body=None, headers=None):
        if path == "/start":
            self.response = MockHTTPResponse(status, {"Location": "https://localhost/end"})
        else:
            self.response = MockHTTPResponse(200, data=b"success")

    monkeypatch.setattr(http.client, "HTTPSConnection", MockHTTPSConnection)
    monkeypatch.setattr(MockHTTPSConnection, "request", mock_request)

    assert _http_get("https://localhost/start") == b"success"


def test_http_get_timeout_passed(monkeypatch):
    captured_timeout = []

    class MockConn:
        def __init__(self, host, timeout=None):
            self.host = host
            self.timeout = timeout
            captured_timeout.append(timeout)

        def request(self, *args, **kwargs):
            pass

        def getresponse(self):
            return MockHTTPResponse(200, data=b"ok")

        def close(self):
            pass

    monkeypatch.setattr(http.client, "HTTPSConnection", MockConn)

    _http_get("https://localhost/timeout_test", timeout=42)
    assert 42 in captured_timeout


def test_new_unsafe_globals():
    def get_scan_result(module, name):
        # Manually construct a GLOBAL opcode: 'c' + module + '\n' + name + '\n'
        data = b"c" + module.encode() + b"\n" + name.encode() + b"\n."
        return scan_pickle_bytes(io.BytesIO(data), "test")

    assert get_scan_result("importlib", "import_module").issues_count == 1
    assert get_scan_result("marshal", "loads").issues_count == 1
    assert get_scan_result("builtins", "__import__").issues_count == 1
    assert get_scan_result("builtins", "setattr").issues_count == 1
    assert get_scan_result("__builtin__", "__import__").issues_count == 1
    assert get_scan_result("__builtin__", "setattr").issues_count == 1
