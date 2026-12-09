# RMCP341-JOB-TEMP-004 — stale temporary job file overwrite in self-update

**Scope:** Runner-MCP #341; future source-only automatic self-update metadata, 9 December 2026.

## Failure mode

Existing #1150 had already corrected the original installed-commit and compatibility metadata writers to refuse stale fixed .tmp paths. The original `SelfUpdateManager._persist_job` used `temporary.write_text()`, which follows a preexisting symbolic link and truncates its referent **before** the intended job-state fsync/atomic replacement. Its generic exception cleanup then unconditionally unlinked a stale foreign temp. A private parent directory is not sufficient to classify a same-UID foreign artifact as owned by the current update attempt.

## Narrow corrective use of the existing writer

Use the already established exclusive `temporary.open("x")` pattern, fchmod the new descriptor 0600 **before** writing, flush and fsync the new job status, then use the existing atomic `os.replace` and fsync the parent. Keep the original temp file descriptor open through write, rename and error cleanup. Delete the temp in error cleanup **only while the pathname still identifies the identical held original inode**. An ever-created boolean by itself is insufficient after foreign inode substitution. Never overwrite or delete an old regular temp or symlink.

Isolated positive/regression cases: stale temp symlink must neither clobber sentinel nor be removed; stale regular temp unchanged; ordinary initial and subsequent job-status replacement succeeds with 0600 and no temp left; injected atomic replace failure cleans only a newly created temp; a foreign regular or symlink replacement just before a failing replace remains untouched.

## Authority limit

Source-only continuation of Runner-MCP draft #1151 (A7-owned metadata recovery); this patch is **not installed** in the pinned 0.1.232→0.1.241→0.1.242 campaign, does not repair the historical 0.1.3 compatibility record, and does not provide original F30 approval/Black epoch/A7 ARM or service install. Keep PR draft until campaign/release ownership admits it. `F30_GO=NO`.
