## 2026-02-07 - Hardening Network Requests in Security Tools
**Vulnerability:** The `_http_get` utility lacked basic security controls like timeouts, redirection limits, and protocol/host validation, making it vulnerable to DoS and SSRF.
**Learning:** Security tools that fetch remote content can become vectors for attacks if they don't apply defensive networking practices. Low-level libraries like `http.client` require manual implementation of protections against infinite redirection and SSRF.
**Prevention:** Implement mandatory timeouts, redirection limits, and host/scheme validation for all network-facing functions.

## 2026-02-07 - Critical Block-list Omissions
**Vulnerability:** Core Python primitives like `setattr` and `__import__` were missing from the dangerous globals block-list.
**Learning:** Attackers can use `setattr` to modify object attributes (e.g., `__class__`) or `__import__` to load arbitrary modules, bypassing simple name-based blocks on modules like `os`.
**Prevention:** Maintain a comprehensive block-list that includes all Python built-ins capable of attribute manipulation or module loading.
