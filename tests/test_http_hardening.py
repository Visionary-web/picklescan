import pytest
from picklescan.scanner import _http_get
from unittest.mock import patch, MagicMock


class HTTPResponse:
    def __init__(self, status, data=None, headers=None):
        self.status = status
        self.reason = "mock reason"
        self.data = data or b""
        self.headers = headers or {}

    def read(self):
        return self.data


class MockHTTPSConnection:
    def __init__(self, host, timeout=None):
        self.host = host
        self.timeout = timeout
        self.response = None

    def request(self, method, path_and_query, body=None, headers={}):
        self.method = method
        self.path = path_and_query
        target = f"{method} https://{self.host}{path_and_query}"

        if target == "GET https://localhost/loop":
            self.response = HTTPResponse(302, headers={"Location": "https://localhost/loop"})
        elif target == "GET https://localhost/301":
            self.response = HTTPResponse(301, headers={"Location": "https://localhost/200"})
        elif target == "GET https://localhost/303":
            self.response = HTTPResponse(303, headers={"Location": "https://localhost/200"})
        elif target == "GET https://localhost/307":
            self.response = HTTPResponse(307, headers={"Location": "https://localhost/200"})
        elif target == "GET https://localhost/308":
            self.response = HTTPResponse(308, headers={"Location": "https://localhost/200"})
        elif target == "GET https://localhost/200":
            self.response = HTTPResponse(200, b"success")
        elif target == "GET https://localhost/relative":
            self.response = HTTPResponse(302, headers={"Location": "/200"})
        elif target == "GET https://localhost/insecure":
            self.response = HTTPResponse(302, headers={"Location": "http://localhost/200"})
        else:
            self.response = HTTPResponse(404)

    def getresponse(self):
        return self.response

    def close(self):
        pass


@patch("http.client.HTTPSConnection", MockHTTPSConnection)
def test_http_get_redirection_loop():
    with pytest.raises(RuntimeError, match="Too many redirections"):
        _http_get("https://localhost/loop")


@patch("http.client.HTTPSConnection", MockHTTPSConnection)
@pytest.mark.parametrize("status", [301, 303, 307, 308])
def test_http_get_redirections(status):
    with patch("http.client.HTTPSConnection") as mock_conn_cls:
        # We need a way to return different responses for the same mock
        mock_conn_200 = MagicMock()
        mock_conn_200.getresponse.return_value = HTTPResponse(200, b"success")

        mock_conn_redir = MagicMock()
        mock_conn_redir.getresponse.return_value = HTTPResponse(status, headers={"Location": "https://localhost/200"})

        def side_effect(host, timeout=None):
            if host == "localhost":
                # This is a bit tricky with side_effect because we don't know the path yet
                # But we can return a mock that handles it
                m = MagicMock()

                def request_side_effect(method, path, body=None, headers={}):
                    if path == f"/{status}":
                        m.getresponse.return_value = HTTPResponse(status, headers={"Location": "https://localhost/200"})
                    else:
                        m.getresponse.return_value = HTTPResponse(200, b"success")

                m.request.side_effect = request_side_effect
                return m
            return MagicMock()

        mock_conn_cls.side_effect = side_effect

        result = _http_get(f"https://localhost/{status}")
        assert result == b"success"


@patch("http.client.HTTPSConnection", MockHTTPSConnection)
def test_http_get_relative_redirection():
    assert _http_get("https://localhost/relative") == b"success"


@patch("http.client.HTTPSConnection", MockHTTPSConnection)
def test_http_get_insecure_redirection_blocked():
    with pytest.raises(RuntimeError, match="Only HTTPS URLs are supported"):
        _http_get("https://localhost/insecure")


def test_http_get_timeout_passed():
    with patch("http.client.HTTPSConnection") as mock_conn_cls:
        mock_conn = MagicMock()
        mock_conn.getresponse.return_value = HTTPResponse(200, b"success")
        mock_conn_cls.return_value = mock_conn

        _http_get("https://localhost/200")

        # Check that timeout=10 was passed to HTTPSConnection
        args, kwargs = mock_conn_cls.call_args
        assert kwargs["timeout"] == 10
