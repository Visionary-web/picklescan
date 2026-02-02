# Sentinel Journal 🛡️

## 2025-05-22 - Hardened HTTPS utility for model fetching
**Vulnerability:** The internal `_http_get` utility was vulnerable to Denial of Service (DoS) via infinite redirection loops and lacked a timeout, potentially hanging the scanner. It also lacked proper validation of redirection protocols.
**Learning:** Using `http.client.HTTPSConnection` directly requires manual implementation of redirection logic and timeouts to be secure. Standardizing on a loop-based approach with a `max_redirects` limit and mandatory `timeout` is essential for network-facing code.
**Prevention:** Always use a timeout for network requests and limit the number of followed redirections. Validate the scheme of redirected URLs to ensure security invariants (like HTTPS-only) are maintained.
