import difflib
from database.db_handler import is_published, get_recent_titles


def is_duplicate(url: str, title: str) -> bool:
    # فحص URL أولاً
    if is_published(url):
        return True
    # فحص التشابه في العنوان (أكثر من 85%)
    recent_titles = get_recent_titles(hours=24)
    for t in recent_titles:
        ratio = difflib.SequenceMatcher(None, title.lower(), t.lower()).ratio()
        if ratio > 0.85:
            return True
    return False
