"""Scope notification suppression to individual background document writes.

Validation, hooks, versions, cache invalidation and the surrounding transaction
remain unchanged. Order documents keep their normal realtime notifications.
"""

from contextlib import contextmanager


@contextmanager
def without_document_notifications(document):
    flags = document.flags
    had_flag = "notify_update" in flags
    previous = flags.get("notify_update")
    flags["notify_update"] = False
    try:
        yield document
    finally:
        if had_flag:
            flags["notify_update"] = previous
        else:
            flags.pop("notify_update", None)
