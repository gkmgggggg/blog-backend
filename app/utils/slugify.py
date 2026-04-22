import re
import time


def slugify(text: str) -> str:
    text = re.sub(r'[\s\u4e00-\u9fa5]+', '-', text.lower())
    text = re.sub(r'[^\w-]', '', text)
    text = re.sub(r'-{2,}', '-', text).strip('-')
    return text or f"post-{int(time.time())}"
