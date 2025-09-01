import unittest
from parser import split_nodes_delimiter, split_nodes_link, split_nodes_image, text_to_textnodes, markdown_to_blocks
from textnode import TextNode, TextType

class TestSplitNodesDelimiter(unittest.TestCase):
    def test_code(self):
        node = TextNode("This is text with a `code block` word", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "`", TextType.CODE)
        self.assertEqual(new_nodes, [
            TextNode("This is text with a ", TextType.TEXT),
            TextNode("code block", TextType.CODE),
            TextNode(" word", TextType.TEXT),
        ])

    def test_bold(self):
        node = TextNode("This is **bold** text", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "**", TextType.BOLD)
        self.assertEqual(new_nodes, [
            TextNode("This is ", TextType.TEXT),
            TextNode("bold", TextType.BOLD),
            TextNode(" text", TextType.TEXT),
        ])

    def test_italic(self):
        node = TextNode("This is _italic_", TextType.TEXT)
        new_nodes = split_nodes_delimiter([node], "_", TextType.ITALIC)
        self.assertEqual(new_nodes, [
            TextNode("This is ", TextType.TEXT),
            TextNode("italic", TextType.ITALIC),
        ])

    def test_unmatched_delimiter(self):
        node = TextNode("This is **broken markdown", TextType.TEXT)
        with self.assertRaises(Exception):
            split_nodes_delimiter([node], "**", TextType.BOLD)

    def test_non_text_nodes(self):
        node = TextNode("already bold", TextType.BOLD)
        result = split_nodes_delimiter([node], "**", TextType.BOLD)
        self.assertEqual(result, [node])

class TestSplitNodesImage(unittest.TestCase):
    def test_split_images(self):
        node = TextNode(
            "This is text with an ![image](https://i.imgur.com/zjjcJKZ.png) and another ![second image](https://i.imgur.com/3elNhQu.png)",
            TextType.TEXT,
        )
        new_nodes = split_nodes_image([node])
        self.assertListEqual(
            [
                TextNode("This is text with an ", TextType.TEXT),
                TextNode("image", TextType.IMAGE, "https://i.imgur.com/zjjcJKZ.png"),
                TextNode(" and another ", TextType.TEXT),
                TextNode("second image", TextType.IMAGE, "https://i.imgur.com/3elNhQu.png"),
            ],
            new_nodes,
        )

    def test_image_at_start_and_end(self):
        node = TextNode(
            "![start](u1) middle ![end](u2)",
            TextType.TEXT,
        )
        new_nodes = split_nodes_image([node])
        self.assertListEqual(
            [
                TextNode("start", TextType.IMAGE, "u1"),
                TextNode(" middle ", TextType.TEXT),
                TextNode("end", TextType.IMAGE, "u2"),
            ],
            new_nodes,
        )

    def test_adjacent_images(self):
        node = TextNode(
            "before ![a](uA)![b](uB) after",
            TextType.TEXT,
        )
        new_nodes = split_nodes_image([node])
        self.assertListEqual(
            [
                TextNode("before ", TextType.TEXT),
                TextNode("a", TextType.IMAGE, "uA"),
                TextNode("b", TextType.IMAGE, "uB"),
                TextNode(" after", TextType.TEXT),
            ],
            new_nodes,
        )

    def test_no_images_passthrough(self):
        node = TextNode("just plain text", TextType.TEXT)
        new_nodes = split_nodes_image([node])
        self.assertListEqual([node], new_nodes)

    def test_non_text_nodes_passthrough(self):
        old_nodes = [
            TextNode("already bold", TextType.BOLD),
            TextNode("plain ![x](u)", TextType.TEXT),
        ]
        new_nodes = split_nodes_image(old_nodes)
        self.assertEqual(new_nodes[0], old_nodes[0])  # unchanged
        self.assertListEqual(
            new_nodes[1:],
            [
                TextNode("plain ", TextType.TEXT),
                TextNode("x", TextType.IMAGE, "u"),
            ],
        )

    def test_no_empty_text_nodes(self):
        node = TextNode("![only](u)", TextType.TEXT)
        new_nodes = split_nodes_image([node])
        self.assertListEqual(
            [TextNode("only", TextType.IMAGE, "u")],
            new_nodes,
        )


class TestSplitNodesLink(unittest.TestCase):
    def test_split_links_multiple(self):
        node = TextNode(
            "This is text with a link [to boot dev](https://www.boot.dev) and [to youtube](https://www.youtube.com/@bootdotdev)",
            TextType.TEXT,
        )
        new_nodes = split_nodes_link([node])
        self.assertListEqual(
            [
                TextNode("This is text with a link ", TextType.TEXT),
                TextNode("to boot dev", TextType.LINK, "https://www.boot.dev"),
                TextNode(" and ", TextType.TEXT),
                TextNode("to youtube", TextType.LINK, "https://www.youtube.com/@bootdotdev"),
            ],
            new_nodes,
        )

    def test_link_at_start_and_end(self):
        node = TextNode(
            "[start](u1) middle [end](u2)",
            TextType.TEXT,
        )
        new_nodes = split_nodes_link([node])
        self.assertListEqual(
            [
                TextNode("start", TextType.LINK, "u1"),
                TextNode(" middle ", TextType.TEXT),
                TextNode("end", TextType.LINK, "u2"),
            ],
            new_nodes,
        )

    def test_adjacent_links(self):
        node = TextNode("before [a](uA)[b](uB) after", TextType.TEXT)
        new_nodes = split_nodes_link([node])
        self.assertListEqual(
            [
                TextNode("before ", TextType.TEXT),
                TextNode("a", TextType.LINK, "uA"),
                TextNode("b", TextType.LINK, "uB"),
                TextNode(" after", TextType.TEXT),
            ],
            new_nodes,
        )

    def test_no_links_passthrough(self):
        node = TextNode("just plain text", TextType.TEXT)
        new_nodes = split_nodes_link([node])
        self.assertListEqual([node], new_nodes)

    def test_non_text_nodes_passthrough(self):
        old_nodes = [
            TextNode("already italic", TextType.ITALIC),
            TextNode("plain [x](u)", TextType.TEXT),
        ]
        new_nodes = split_nodes_link(old_nodes)
        self.assertEqual(new_nodes[0], old_nodes[0])  # unchanged
        self.assertListEqual(
            new_nodes[1:],
            [
                TextNode("plain ", TextType.TEXT),
                TextNode("x", TextType.LINK, "u"),
            ],
        )

    def test_no_empty_text_nodes(self):
        node = TextNode("[only](u)", TextType.TEXT)
        new_nodes = split_nodes_link([node])
        self.assertListEqual(
            [TextNode("only", TextType.LINK, "u")],
            new_nodes,
        )

    def test_images_untouched_by_link_split(self):
        # Ensure link splitter doesn't try to parse images
        node = TextNode("mix ![img](imgurl) and [link](linkurl)", TextType.TEXT)
        after_links = split_nodes_link([node])
        # Should still contain the image markdown in a TEXT node
        self.assertIn(TextNode("mix ![img](imgurl) and ", TextType.TEXT), after_links)
        self.assertIn(TextNode("link", TextType.LINK, "linkurl"), after_links)

class TestTextToTextNodes(unittest.TestCase):
    def test_text_to_textnodes(self):
        text = (
            "This is **text** with an _italic_ word and a `code block` "
            "and an ![obi wan image](https://i.imgur.com/fJRm4Vk.jpeg) "
            "and a [link](https://boot.dev)"
        )
        nodes = text_to_textnodes(text)
        expected = [
            TextNode("This is ", TextType.TEXT),
            TextNode("text", TextType.BOLD),
            TextNode(" with an ", TextType.TEXT),
            TextNode("italic", TextType.ITALIC),
            TextNode(" word and a ", TextType.TEXT),
            TextNode("code block", TextType.CODE),
            TextNode(" and an ", TextType.TEXT),
            TextNode("obi wan image", TextType.IMAGE, "https://i.imgur.com/fJRm4Vk.jpeg"),
            TextNode(" and a ", TextType.TEXT),
            TextNode("link", TextType.LINK, "https://boot.dev"),
        ]
        self.assertEqual(nodes, expected)

class TestMarkdownToBlocks(unittest.TestCase):
    def test_markdown_to_blocks(self):
        md = """This is **bolded** paragraph

This is another paragraph with _italic_ text and `code` here
This is the same paragraph on a new line

- This is a list
- with items
"""
        blocks = markdown_to_blocks(md)
        self.assertEqual(
            blocks,
            [
                "This is **bolded** paragraph",
                "This is another paragraph with _italic_ text and `code` here\nThis is the same paragraph on a new line",
                "- This is a list\n- with items",
            ],
        )

if __name__ == "__main__":
    unittest.main()
