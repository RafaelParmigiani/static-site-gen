import re

def extract_markdown_images(text: str):
    """
    Extract all markdown images from text.
    Returns a list of (alt_text, url) tuples.
    """
    pattern = r"!\[([^\[\]]*)\]\(([^\(\)]*)\)"
    return re.findall(pattern, text)


def extract_markdown_links(text: str):
    """
    Extract all markdown links from text.
    Returns a list of (anchor_text, url) tuples.
    """
    pattern = r"(?<!!)\[([^\[\]]*)\]\(([^\(\)]*)\)"
    return re.findall(pattern, text)
