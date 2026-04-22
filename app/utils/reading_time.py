import re


def calc_reading_time(html_content: str) -> int:
    text = re.sub(r'<[^>]+>', '', html_content)
    return max(1, -(-len(text) // 300))
