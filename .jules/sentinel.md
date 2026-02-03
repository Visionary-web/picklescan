## 2025-05-22 - Hardened _http_get against SSRF and DoS
**Vulnerability:** The `_http_get` function was vulnerable to Server-Side Request Forgery (SSRF) and Denial of Service (DoS) attacks. It blindly followed redirects (including relative paths which it handled incorrectly), lacked a timeout, and only supported a single redirect status code (302). It also didn't validate the URL scheme, potentially allowing redirects to insecure or unexpected protocols.

**Learning:** Network-facing utilities must always have defense-in-depth measures. Simple redirect following can lead to infinite loops or exposure of internal services if the destination isn't validated. Relative redirects are common and must be handled correctly using `urljoin`.

**Prevention:** Always implement:
1. Strict redirect limits.
2. Timeouts for all network operations.
3. URL scheme validation (e.g., HTTPS only).
4. Correct handling of relative URLs.
5. Support for all standard redirect status codes (301, 302, 303, 307, 308).
