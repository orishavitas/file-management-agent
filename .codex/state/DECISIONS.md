# Decisions

- Default Codex mode for this repo is `workspace-write` with `on-request` approvals.
- Full-access/no-approval mode is not part of this repo workflow unless the work is inside a disposable container.
- Deletion is prohibited as a first action. If deletion is required, create and verify a backup plus rollback point before removing anything.
- Incoming files default to `_common/_inbox`; SKU-folder routing is allowed only when a filename SKU code maps to exactly one existing SKU folder and the subfolder rule is HIGH confidence.
