# Sentinel Security Journal

## 2025-05-22 - Insecure HTTP client implementation in scanner
**Vulnerability:** The `_http_get` utility was vulnerable to Denial of Service (DoS) via infinite redirections and lack of timeouts. It also had limited support for redirection status codes and did not enforce HTTPS on redirections, potentially allowing SSRF or protocol smuggling.
**Learning:** Hand-rolled HTTP clients using `http.client` often miss critical security features that are standard in libraries like `requests` or `httpx`. In this codebase, `_http_get` was used to fetch models from potentially untrusted URLs.
**Prevention:** Always implement timeouts and redirection limits when fetching external resources. Use `urllib.parse.urljoin` for safe URL construction and enforce secure schemes (HTTPS) for all network requests.
