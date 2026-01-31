# Sentinel Journal

## 2025-05-14 - Scanner and Network Hardening
**Vulnerability:** The `_http_get` utility was vulnerable to Denial of Service (DoS) via infinite redirects and connection hangs. Additionally, the scanner block-list was missing critical dangerous globals like `__import__` and `setattr`, allowing for potential bypasses.
**Learning:** Internal utilities used for fetching remote models must implement standard network safety patterns (timeouts, redirect limits). Relying on default `Suspicious` classification for core Python builtins like `__import__` is insufficient for a security tool; they must be explicitly blocked as `Dangerous`.
**Prevention:** Always implement recursion limits for redirects and mandatory timeouts for network calls. Regularly audit the `_unsafe_globals` list against known bypass techniques and ensure that all variants of a dangerous function (e.g., across Python 2 and 3 builtins) are covered.
