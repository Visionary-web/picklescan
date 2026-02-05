import http.client
import urllib.parse
import pytest
from picklescan.scanner import _http_get

class MockHTTPResponse:
    def __init__(self, status, headers=None, data=b""):
        self.status = status
        self.headers = headers or {}
        self.reason = "Mock Reason"
        self.data = data

    def read(self):
        return self.data

class MockHTTPSConnection:
    def __init__(self, host, timeout=None):
        self.host = host
        self.timeout = timeout
        self.requests = []

    def request(self, method, url, body=None, headers=None):
        self.requests.append((method, url, body, headers))

    def getresponse(self):
        # This will be overridden by tests
        return MockHTTPResponse(200, {}, b"ok")

    def close(self):
        pass

def test_http_get_infinite_redirection(monkeypatch):
    monkeypatch.setattr(http.client, "HTTPSConnection", MockHTTPSConnection)

    def mock_getresponse(self):
        return MockHTTPResponse(302, {"Location": "https://localhost/loop"})

    monkeypatch.setattr(MockHTTPSConnection, "getresponse", mock_getresponse)

    # This should currently fail with RecursionError or hang if not for the limit
    # After hardening, it should raise a RuntimeError about too many redirects
    with pytest.raises(RuntimeError, match="Too many redirections"):
        _http_get("https://localhost/start")

def test_http_get_supported_redirections(monkeypatch):
    monkeypatch.setattr(http.client, "HTTPSConnection", MockHTTPSConnection)

    responses = [
        MockHTTPResponse(301, {"Location": "https://localhost/302"}),
        MockHTTPResponse(302, {"Location": "https://localhost/303"}),
        MockHTTPResponse(303, {"Location": "https://localhost/307"}),
        MockHTTPResponse(307, {"Location": "https://localhost/308"}),
        MockHTTPResponse(308, {"Location": "https://localhost/final"}),
        MockHTTPResponse(200, {}, b"success")
    ]

    def mock_getresponse(self):
        return responses.pop(0)

    monkeypatch.setattr(MockHTTPSConnection, "getresponse", mock_getresponse)

    # This will fail currently because _http_get only handles 302
    assert _http_get("https://localhost/start") == b"success"

def test_http_get_relative_redirection(monkeypatch):
    monkeypatch.setattr(http.client, "HTTPSConnection", MockHTTPSConnection)

    responses = [
        MockHTTPResponse(302, {"Location": "/relative/path"}),
        MockHTTPResponse(200, {}, b"relative_success")
    ]

    def mock_getresponse(self):
        return responses.pop(0)

    monkeypatch.setattr(MockHTTPSConnection, "getresponse", mock_getresponse)

    # This might fail currently if _http_get doesn't handle relative URLs in Location
    assert _http_get("https://localhost/start") == b"relative_success"

def test_http_get_timeout_passed(monkeypatch):
    timeout_captured = []

    class MockHTTPSConnectionWithTimeout(MockHTTPSConnection):
        def __init__(self, host, timeout=None):
            super().__init__(host, timeout)
            timeout_captured.append(timeout)

    monkeypatch.setattr(http.client, "HTTPSConnection", MockHTTPSConnectionWithTimeout)

    _http_get("https://localhost/test")

    # Verify that a timeout was passed to HTTPSConnection
    assert len(timeout_captured) > 0
    assert timeout_captured[0] == 10

def test_http_get_https_enforcement(monkeypatch):
    monkeypatch.setattr(http.client, "HTTPSConnection", MockHTTPSConnection)

    def mock_getresponse(self):
        return MockHTTPResponse(302, {"Location": "http://insecure.com/evil"})

    monkeypatch.setattr(MockHTTPSConnection, "getresponse", mock_getresponse)

    # Redirection to non-HTTPS should be blocked
    with pytest.raises(RuntimeError, match="Only HTTPS is supported"):
        _http_get("https://localhost/start")
