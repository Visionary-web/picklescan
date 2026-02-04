## 2026-02-04 - Hardened HTTP client for remote scanning

**Vulnerability:** The internal `_http_get` function lacked timeouts, redirection limits, and didn't enforce HTTPS. This made the scanner vulnerable to DoS via hanging connections or infinite redirection loops, and protocol downgrade/smuggling.

**Learning:** When implementing custom HTTP fetching logic using low-level libraries like `http.client`, security features like timeouts and redirect limits must be manually implemented. Relying on default behavior often leads to vulnerabilities.

**Prevention:** Always use a well-established, secure HTTP library (like `requests` or `httpx`) if possible. If a custom implementation is required, ensure it includes timeouts, redirection limits, and validates schemes and hosts.
