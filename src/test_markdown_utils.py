import unittest
from markdown_utils import extract_markdown_images, extract_markdown_links

class TestMarkdownUtils(unittest.TestCase):
    def test_extract_markdown_images(self):
        matches = extract_markdown_images(
            "This is text with an ![image](https://i.imgur.com/zjjcJKZ.png)"
        )
        self.assertListEqual([("image", "https://i.imgur.com/zjjcJKZ.png")], matches)

    def test_extract_multiple_images(self):
        matches = extract_markdown_images(
            "![one](url1) and ![two](url2)"
        )
        self.assertListEqual([("one", "url1"), ("two", "url2")], matches)

    def test_extract_markdown_links(self):
        matches = extract_markdown_links(
            "Click [here](https://boot.dev) for more."
        )
        self.assertListEqual([("here", "https://boot.dev")], matches)

    def test_extract_multiple_links(self):
        matches = extract_markdown_links(
            "Links: [a](urlA) and [b](urlB)"
        )
        self.assertListEqual([("a", "urlA"), ("b", "urlB")], matches)

    def test_images_and_links_mixed(self):
        text = "Mix ![img](imgurl) and [link](linkurl)"
        imgs = extract_markdown_images(text)
        links = extract_markdown_links(text)
        self.assertListEqual([("img", "imgurl")], imgs)
        self.assertListEqual([("link", "linkurl")], links)
