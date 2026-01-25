## 2025-05-15 - Hardening HTTP fetching and Pickle global block-list
**Vulnerability:** The `_http_get` function was vulnerable to infinite redirection loops (DoS) and potential SSRF by allowing unvalidated redirects and lacking a timeout. Additionally, the pickle global block-list missed critical primitives like `__import__` and `setattr`.
**Learning:** Even security tools themselves can have basic security flaws in their auxiliary functions (like fetching remote data). Recursive redirect handlers MUST have a depth limit and protocol enforcement.
**Prevention:** Always implement timeouts and redirection limits for any network-facing utility. Regularly review and update block-lists for serialization formats like Pickle as new bypass techniques emerge.
