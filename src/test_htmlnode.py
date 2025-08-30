import unittest

from htmlnode import HTMLNode, LeafNode, ParentNode


class TestHTMLNode(unittest.TestCase):
    def test_props_to_html_single(self):
        node = HTMLNode(tag="a", props={"href": "https://example.com"})
        self.assertEqual(node.props_to_html(), ' href="https://example.com"')

    def test_props_to_html_multiple(self):
        node = HTMLNode(tag="a", props={
            "href": "https://example.com",
            "target": "_blank"
        })
        result = node.props_to_html()
        # Both attrs should appear with a leading space
        self.assertIn(' href="https://example.com"', result)
        self.assertIn(' target="_blank"', result)

    def test_props_to_html_none(self):
        node = HTMLNode(tag="p", value="Hello")
        self.assertEqual(node.props_to_html(), "")

    def test_repr(self):
        node = HTMLNode("p", "Hello", None, {"class": "text"})
        repr_str = repr(node)
        self.assertIn("p", repr_str)
        self.assertIn("Hello", repr_str)
        self.assertIn("class", repr_str)

class TestLeafNode(unittest.TestCase):
    def test_leaf_to_html_p(self):
        node = LeafNode("p", "Hello, world!")
        self.assertEqual(node.to_html(), "<p>Hello, world!</p>")

    def test_leaf_to_html_a_with_props(self):
        node = LeafNode("a", "Click me!", {"href": "https://www.google.com"})
        self.assertEqual(
            node.to_html(),
            '<a href="https://www.google.com">Click me!</a>'
        )

    def test_leaf_to_html_raw_text(self):
        node = LeafNode(None, "Just text")
        self.assertEqual(node.to_html(), "Just text")

    def test_leaf_to_html_raises_if_no_value(self):
        with self.assertRaises(ValueError):
            LeafNode("p", None)

class TestParentNode(unittest.TestCase):
    def test_to_html_with_children(self):
        child_node = LeafNode("span", "child")
        parent_node = ParentNode("div", [child_node])
        self.assertEqual(parent_node.to_html(), "<div><span>child</span></div>")

    def test_to_html_with_grandchildren(self):
        grandchild_node = LeafNode("b", "grandchild")
        child_node = ParentNode("span", [grandchild_node])
        parent_node = ParentNode("div", [child_node])
        self.assertEqual(
            parent_node.to_html(),
            "<div><span><b>grandchild</b></span></div>",
        )

    def test_parent_with_props(self):
        child = LeafNode("span", "x")
        parent = ParentNode("div", [child], {"class": "wrap"})
        self.assertEqual(parent.to_html(), '<div class="wrap"><span>x</span></div>')

    def test_parent_empty_children_ok(self):
        # Empty list is allowed => renders empty tag pair
        parent = ParentNode("section", [])
        self.assertEqual(parent.to_html(), "<section></section>")

    def test_parent_missing_tag_raises(self):
        child = LeafNode("em", "hi")
        parent = ParentNode(None, [child])
        with self.assertRaises(ValueError):
            parent.to_html()

    def test_parent_missing_children_raises(self):
        parent = ParentNode("div", None)
        with self.assertRaises(ValueError):
            parent.to_html()            

if __name__ == "__main__":
    unittest.main()
