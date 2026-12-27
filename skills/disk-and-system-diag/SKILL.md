---
name: "disk-and-system-diag"
description: "Fast, non-destructive OS, disk, memory, and process diagnostics with safe timeouts"
---
# Disk and System Diagnostics

1. Run read-only commands first (`df -h`, `du -sh`, `free -h`, `ps`, `ss -tulnp`) to avoid mutating live state.
2. Bound scans with depth limits and timeouts so large trees or slow mounts do not stall the session.
3. Identify exact consumers (paths, PIDs, ports, exit codes) before proposing any cleanup or restart.
4. Prefer targeted, reversible actions over sweeping deletes or broad process kills.
5. Re-measure after any approved change to confirm headroom, health, or port availability improved.
