"""Wake the configured desktop chat using Codex's native background deep link."""
import os
from uuid import UUID


def wake_url(thread_id):
    # Accept only a chat UUID, never arbitrary command text or navigation URLs.
    return 'codex://threads/wake/' + str(UUID(str(thread_id)))


def wake_desktop(config, opener=None):
    """Start the registered desktop app without navigating to its main window.

    The native wake route resumes a chat only if it already has queued work.
    It does not create a chat or submit a message. Repeated launches are handled
    by the desktop app's existing single-instance routing.
    """
    url = wake_url(config['thread'])
    (opener or os.startfile)(url)
    return url
