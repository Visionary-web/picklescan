import pytest
from picklescan.scanner import _http_get
from unittest.mock import patch


class MockResponse:
    def __init__(self, status, headers=None, data=b""):
        self.status = status
        self.headers = headers or {}
        self.reason = "Mock"
        self.data = data

    def read(self):
        return self.data


class MockConnection:
    def __init__(self, host, timeout=None):
        self.host = host
        self.timeout = timeout
        self.request_path = None

    def request(self, method, path, body=None, headers=None):
        self.request_path = path

    def getresponse(self):
        if self.request_path == "/redirect-infinite":
            return MockResponse(302, {"Location": "https://example.com/redirect-infinite"})
        if self.request_path == "/redirect-to-http":
            return MockResponse(302, {"Location": "http://example.com/evil"})
        if self.request_path == "/redirect-to-local":
            return MockResponse(302, {"Location": "https://127.0.0.1/admin"})
        if self.request_path == "/relative-redirect":
            return MockResponse(302, {"Location": "other-path"})
        if self.request_path == "/other-path":
            return MockResponse(200, data=b"success")
        return MockResponse(200, data=b"ok")

    def close(self):
        pass


def test_http_get_redirection_limit():
    with patch("http.client.HTTPSConnection", MockConnection):
        with pytest.raises(RuntimeError, match="Too many redirections"):
            _http_get("https://example.com/redirect-infinite")


def test_http_get_timeout_passed():
    with patch("http.client.HTTPSConnection") as MockConn:
        MockConn.return_value.getresponse.return_value = MockResponse(200)
        _http_get("https://example.com/ok", timeout=42)
        args, kwargs = MockConn.call_args
        assert kwargs["timeout"] == 42


def test_http_get_insecure_scheme():
    with pytest.raises(RuntimeError, match="Insecure URL scheme"):
        _http_get("http://example.com/ok")


def test_http_get_loopback_blocking():
    for host in ["localhost", "127.0.0.1", "0.0.0.0", "::1", "[::1]"]:
        with pytest.raises(RuntimeError, match="Invalid host"):
            _http_get(f"https://{host}/ok")


def test_http_get_relative_redirection_success():
    with patch("http.client.HTTPSConnection", MockConnection):
        assert _http_get("https://example.com/relative-redirect") == b"success"


def test_http_get_redirect_to_http_blocked():
    with patch("http.client.HTTPSConnection", MockConnection):
        with pytest.raises(RuntimeError, match="Insecure URL scheme 'http'"):
            _http_get("https://example.com/redirect-to-http")


def test_http_get_redirect_to_local_blocked():
    with patch("http.client.HTTPSConnection", MockConnection):
        with pytest.raises(RuntimeError, match="Invalid host '127.0.0.1'"):
            _http_get("https://example.com/redirect-to-local")


def test_http_get_supported_redirect_codes():
    for code in [301, 302, 303, 307, 308]:
        with patch("http.client.HTTPSConnection") as MockConn:
            # First call returns redirect, second call returns 200
            MockConn.return_value.getresponse.side_effect = [
                MockResponse(code, {"Location": "https://example.com/target"}),
                MockResponse(200, data=f"success-{code}".encode()),
            ]
            assert _http_get("https://example.com/start") == f"success-{code}".encode()
