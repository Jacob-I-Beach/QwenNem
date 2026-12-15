# Phone access and application lifecycle

The host in [qwen_host.py](tools/qwen_host.py) is a Windows research implementation of private browser access. The browser path relies on a separate paired device identity and private network. The host checks the configured peer before opening the desktop session. The model can be unloaded while the small entry service remains available.

The [browser adapter](tools/desktop-phone.mjs), [local launcher](Start%20Local%20Qwen%20Desktop.ps1) and [lifecycle source](Phone%20Access.ps1) document the integration. Peer addresses, enrollment state and credentials are intentionally local. The repository does not expose a live endpoint or include an installed Desktop client.
