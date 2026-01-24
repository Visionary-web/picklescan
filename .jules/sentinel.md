## 2025-05-15 - [Insecure HTTP Client Utilities]
**Vulnerability:** The internal `_http_get` function lacked redirection limits and timeouts, making the scanner vulnerable to DoS via infinite loops or hanging connections. It also failed to handle relative redirections correctly and didn't validate the HTTPS scheme.
**Learning:** Standard library lower-level HTTP clients (like `http.client`) require explicit configuration for security features that higher-level libraries (like `requests` or `httpx`) might handle by default.
**Prevention:** Always implement max redirections, timeouts, and scheme validation when building custom HTTP client wrappers. Use `urllib.parse.urljoin` for robust redirection handling.
