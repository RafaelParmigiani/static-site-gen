from textnode import TextNode, TextType

def split_nodes_delimiter(old_nodes, delimiter, text_type):
    new_nodes = []
    for node in old_nodes:
        # Only split plain text nodes
        if node.text_type != TextType.TEXT:
            new_nodes.append(node)
            continue

        parts = node.text.split(delimiter)

        # Invalid markdown if we have odd number of delimiters
        if len(parts) % 2 == 0:
            raise Exception(f"Unmatched delimiter {delimiter} in text: {node.text}")

        for i, part in enumerate(parts):
            if part == "":
                continue
            if i % 2 == 0:
                # Even index → normal text
                new_nodes.append(TextNode(part, TextType.TEXT))
            else:
                # Odd index → special type
                new_nodes.append(TextNode(part, text_type))

    return new_nodes