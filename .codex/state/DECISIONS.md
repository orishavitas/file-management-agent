# Decisions

- Default Codex mode for this repo is `workspace-write` with `on-request` approvals.
- Full-access/no-approval mode is not part of this repo workflow unless the work is inside a disposable container.
- Deletion is prohibited as a first action. If deletion is required, create and verify a backup plus rollback point before removing anything.
- Incoming files default to `_common/_inbox`; SKU-folder routing is allowed only when a filename SKU code maps to exactly one existing SKU folder and the subfolder rule is HIGH confidence.
- User-granted command approvals are durable within the repo for the same approved command shape; reuse them without asking again unless the operation becomes broader, newly destructive, or the tool requires fresh approval.
- Git requests are pre-authorized by default. Run non-destructive git commands without asking; for destructive git operations, create and verify a backup or rollback point first, then continue within scope.
- Helm dashboard uses flat root-level Next.js directories (`app/`, `components/`, `lib/`, `drizzle/`) inside this repo rather than a separate `src/` tree.
