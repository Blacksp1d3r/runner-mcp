# RMCP341-RESTART-005 — original restart marker temp cleanup can erase foreign pathname

**Scope:** Runner-MCP #341 automatic first-party update restart marker persistence; 9 December 2026.

## Exact failure cause

The original `_write_restart_marker` guarded an expected fixed temporary filename by separate `is_symlink()` and `exists()` probes and then used exclusive `open("x")`, but its `except OSError` handler unconditionally unlinked that temporary name. A same-UID writer could place a foreign regular file or symlink **between the absence checks and exclusive open**, causing `FileExistsError` followed by deletion of that foreign object. If a temp was created and later replaced before failed atomic rename, unconditional cleanup could also delete a foreign replacement. The original owner-only directory does not prove that the *current* writer owns a file encountered after a race.

## Limited correction

Reuse the existing fixed restart-marker path/component and `os.replace`, without a new updater/controller. Add exclusive 0600 descriptor creation, `O_NOFOLLOW` where available, durable write, hold the exact original inode until replacement and cleanup, compare the pre-replace inode to pathname, fsync the parent and unlink only the exact original still-held inode after failure. The original unique-marker no-overwrite check and existing component/revision selector remain. An owner approval, A6 or A7 receipt is NOT minted.

Negative tests: foreign symlink inserted after absence check is retained untouched; foreign regular or symlink substituted during a failing replace remains untouched. Positive test: normal first restart marker is 0600, byte-correct, has no temp and denies a second pending restart marker.

## Boundary

Source-only continuation of existing Runner-MCP draft #1151. Not part of pinned active .232→.241→.242 update and does not authorize FIRST-A, Fabric/F30, SQL/Black epoch, native A7 ARM, rollback, requester ACK or any live service effect. `F30_GO=NO`.
