## 2025-05-22 - Hardening Scanner and Network Fetching

**Vulnerability:** The internal network utility `_http_get` lacked redirection limits and timeouts, making the scanner vulnerable to Denial-of-Service (DoS) via infinite redirection loops or slow-loris style attacks. Additionally, the dangerous globals list was missing several critical primitives (`importlib`, `marshal`, `__import__`, `setattr`) that could be used for evasion.

**Learning:** Rudimentary network-fetching implementations in security tools can become attack vectors themselves. Standardizing on HTTPS enforcement, timeouts, and redirection limits is essential for robustness. Furthermore, `__import__` and `setattr` should be treated as high-severity (Dangerous) rather than just Suspicious, as they are frequently used to dynamically resolve and invoke other dangerous functions.

**Prevention:** Always use timeouts and redirection limits when implementing network-fetching logic. Maintain a comprehensive and regularly updated blocklist of dangerous Python globals, specifically focusing on those that enable dynamic code execution or module resolution.
