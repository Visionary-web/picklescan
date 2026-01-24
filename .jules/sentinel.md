## 2025-05-15 - [Insecure HTTP Client Utilities]
**Vulnerability:** The internal `_http_get` function lacked redirection limits and timeouts, making the scanner vulnerable to DoS via infinite loops or hanging connections. It also failed to handle relative redirections correctly and didn't validate the HTTPS scheme.
**Learning:** Standard library lower-level HTTP clients (like `http.client`) require explicit configuration for security features that higher-level libraries (like `requests` or `httpx`) might handle by default.
**Prevention:** Always implement max redirections, timeouts, and scheme validation when building custom HTTP client wrappers. Use `urllib.parse.urljoin` for robust redirection handling.

## 2025-05-15 - [Blocklist Bypasses via Dynamic Imports]
**Vulnerability:** The `_unsafe_globals` blocklist lacked several powerful dynamic import and code execution primitives (`importlib`, `marshal`, `builtins.__import__`, `builtins.setattr`), which allowed malicious pickles to bypass "Malware Found" detection by being marked only as "Suspicious".
**Learning:** Any global marked as "Suspicious" but not "Dangerous" does not trigger a non-zero exit code or an infected file report. This creates a large attack surface if the blocklist is not comprehensive.
**Prevention:** Explicitly block dynamic import modules (`importlib`) and low-level execution primitives (`marshal`) in addition to high-level ones like `eval` and `os.system`.
