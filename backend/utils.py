import time
import re
import bleach
from typing import Dict
from collections import deque, Counter

# ----- Sanitization -----
def sanitize_text(s: str) -> str:
    # Remove control characters, trim, and strip HTML tags
    s = re.sub(r'[\x00-\x1f\x7f]+', ' ', s)
    s = bleach.clean(s, tags=[], strip=True)
    return s.strip()

# ----- Simple spam filtering -----
def looks_like_spam(message: str) -> bool:
    if not message or len(message) < 3:
        return True
    # repetitive content check: same word >60% of words
    words = re.findall(r'\w+', message.lower())
    if not words:
        return True
    counts = Counter(words)
    most_common_count = counts.most_common(1)[0][1]
    if most_common_count / len(words) > 0.6:
        return True
    # repeated character spam (aaaaa)
    if re.fullmatch(r'(.)\1{4,}', message):
        return True
    return False

# ----- Simple in-memory rate limiter -----
class RateLimiter:
    """
    Sliding window limiter: keep timestamps deque per ip.
    Limit by COUNT requests within WINDOW seconds.
    Not suitable for multi-process production — use Redis.
    """
    def __init__(self, count: int = 5, window: int = 600):
        self.count = count
        self.window = window
        self.data: Dict[str, deque] = {}

    def hit(self, key: str) -> bool:
        now = time.time()
        dq = self.data.get(key)
        if dq is None:
            dq = deque()
            self.data[key] = dq
        # purge old
        while dq and dq[0] <= now - self.window:
            dq.popleft()
        if len(dq) >= self.count:
            return False
        dq.append(now)
        return True

# ----- CSRF helpers (server simply checks token equality) -----
import secrets
def generate_csrf_token() -> str:
    return secrets.token_urlsafe(32)
