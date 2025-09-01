from enum import Enum, auto

class BlockType(Enum):
    PARAGRAPH = auto()
    HEADING = auto()
    CODE = auto()
    QUOTE = auto()
    UNORDERED_LIST = auto()
    ORDERED_LIST = auto()

def block_to_block_type(block: str) -> BlockType:
    # Heading: starts with 1–6 # followed by space
    if block.startswith("#"):
        hashes = 0
        for char in block:
            if char == "#":
                hashes += 1
            else:
                break
        if 1 <= hashes <= 6 and block[hashes:hashes+1] == " ":
            return BlockType.HEADING

    # Code block: triple backticks start and end
    if block.startswith("```") and block.endswith("```"):
        return BlockType.CODE

    # Quote block: every line starts with >
    lines = block.split("\n")
    if all(line.startswith(">") for line in lines):
        return BlockType.QUOTE

    # Unordered list: every line starts with "- "
    if all(line.startswith("- ") for line in lines):
        return BlockType.UNORDERED_LIST

    # Ordered list: every line starts with N. (incrementing)
    is_ordered = True
    for i, line in enumerate(lines, start=1):
        if not line.startswith(f"{i}. "):
            is_ordered = False
            break
    if is_ordered and len(lines) > 1:  # must be more than one line
        return BlockType.ORDERED_LIST

    # Fallback: paragraph
    return BlockType.PARAGRAPH
