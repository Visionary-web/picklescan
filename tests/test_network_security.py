import http.client
import pytest
from picklescan.scanner import _http_get


class MockHTTPResponse:
    def __init__(self, status, headers=None, data=b""):
        self.status = status
        self.headers = headers or {}
        self.data = data
        self.reason = "Mock Reason"

    def read(self):
        return self.data

    def getheader(self, name, default=None):
        return self.headers.get(name, default)


class MockHTTPSConnection:
    def __init__(self, host, timeout=None):
        self.host = host
        self.timeout = timeout
        self.response = None
        self._request_called = False

    def request(self, method, url, body=None, headers=None):
        self._request_called = True

    def getresponse(self):
        return self.response

    def close(self):
        pass


def test_http_get_infinite_redirect(monkeypatch):
    redirect_count = 0

    def mock_request(self, method, url, body=None, headers=None):
        nonlocal redirect_count
        redirect_count += 1
        self.response = MockHTTPResponse(302, {"Location": "https://localhost/loop"})

    monkeypatch.setattr(http.client.HTTPSConnection, "__init__", MockHTTPSConnection.__init__)
    monkeypatch.setattr(http.client.HTTPSConnection, "request", mock_request)
    monkeypatch.setattr(http.client.HTTPSConnection, "getresponse", MockHTTPSConnection.getresponse)
    monkeypatch.setattr(http.client.HTTPSConnection, "close", MockHTTPSConnection.close)

    with pytest.raises(RuntimeError, match="Max redirections reached"):
        _http_get("https://localhost/loop")

    # It should have tried 6 times (1 initial + 5 redirects) before failing
    assert redirect_count == 6


def test_http_get_relative_redirect(monkeypatch):
    calls = []

    def mock_request(self, method, url, body=None, headers=None):
        calls.append((self.host, url))
        if len(calls) == 1:
            self.response = MockHTTPResponse(302, {"Location": "/relative"})
        else:
            self.response = MockHTTPResponse(200, data=b"success")

    monkeypatch.setattr(http.client.HTTPSConnection, "__init__", MockHTTPSConnection.__init__)
    monkeypatch.setattr(http.client.HTTPSConnection, "request", mock_request)
    monkeypatch.setattr(http.client.HTTPSConnection, "getresponse", MockHTTPSConnection.getresponse)
    monkeypatch.setattr(http.client.HTTPSConnection, "close", MockHTTPSConnection.close)

    assert _http_get("https://localhost/start") == b"success"
    assert len(calls) == 2
    assert calls[0] == ("localhost", "/start")
    assert calls[1] == ("localhost", "/relative")


def test_http_get_various_redirects(monkeypatch):
    for status in (301, 302, 303, 307, 308):
        calls = []

        def mock_request(self, method, url, body=None, headers=None):
            calls.append(url)
            if len(calls) == 1:
                self.response = MockHTTPResponse(status, {"Location": "https://localhost/next"})
            else:
                self.response = MockHTTPResponse(200, data=b"done")

        monkeypatch.setattr(http.client.HTTPSConnection, "request", mock_request)
        assert _http_get("https://localhost/start") == b"done"
        assert len(calls) == 2


def test_http_get_https_enforcement():
    with pytest.raises(RuntimeError, match="URL scheme must be HTTPS"):
        _http_get("http://localhost/insecure")


def test_http_get_timeout(monkeypatch):
    timeouts = []

    def mock_init(self, host, timeout=None):
        timeouts.append(timeout)
        self.host = host
        self.timeout = timeout
        self.response = MockHTTPResponse(200, data=b"ok")

    monkeypatch.setattr(http.client.HTTPSConnection, "__init__", mock_init)
    monkeypatch.setattr(http.client.HTTPSConnection, "request", MockHTTPSConnection.request)
    monkeypatch.setattr(http.client.HTTPSConnection, "getresponse", MockHTTPSConnection.getresponse)
    monkeypatch.setattr(http.client.HTTPSConnection, "close", MockHTTPSConnection.close)

    _http_get("https://localhost/foo")
    assert timeouts == [10]
