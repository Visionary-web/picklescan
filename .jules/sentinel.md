## 2025-05-15 - Scanner Bypass via Builtin Functions
**Vulnerability:** The scanner failed to flag `builtins.__import__` and `builtins.setattr` as Dangerous, allowing potential remote code execution bypasses.
**Learning:** Standard builtin functions can be used to dynamically load modules or modify objects, which are common techniques to evade static analysis if not explicitly blocked.
**Prevention:** Maintain a comprehensive block-list of all dangerous builtin functions and regularly review security advisories for new bypass techniques.

## 2025-05-15 - Insecure Network Operations in _http_get
**Vulnerability:** The `_http_get` utility lacked timeouts, redirection limits, and protocol enforcement, making the application vulnerable to Denial of Service (DoS) and potential SSRF/protocol downgrade attacks.
**Learning:** Custom network wrappers often overlook basic security controls like timeouts and redirect validation, which are essential when interacting with external services.
**Prevention:** Always use established libraries for network requests or implement strict validation for timeouts, redirection limits, and secure protocols (HTTPS).
