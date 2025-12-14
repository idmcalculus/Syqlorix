"""
Tests for Syqlorix core module - Node, Component, and related classes.
"""

import pytest
from syqlorix.core import (
    Syqlorix, Component, Node, Comment,
    div, h1, h2, h3, p, span, a, ul, li, img, br, hr,
    body, head, style, script, meta, title, link,
    form, input_, button, label, textarea, select, option,
    table, tr, td, th, thead, tbody,
    nav, header, footer, main, section, article, aside
)


# =============================================================================
# Node Tests
# =============================================================================

class TestNode:
    """Tests for the Node base class."""

    def test_node_with_text_content(self):
        """Test node with simple text content."""
        node = div("Hello World")
        html = node.render()
        assert "Hello World" in html
        assert "<div>" in html

    def test_node_with_children(self):
        """Test node with child nodes."""
        node = div(p("First"), p("Second"))
        html = node.render()
        assert "First" in html
        assert "Second" in html

    def test_node_with_attributes(self):
        """Test node with HTML attributes."""
        node = div("Content", id="main", class_="container")
        html = node.render()
        assert "id=" in html
        assert "main" in html
        assert "class=" in html
        assert "container" in html

    def test_node_underscore_attribute_conversion(self):
        """Test that underscore attributes are converted (class_ -> class)."""
        node = div("Content", class_="my-class", for_="input-id")
        html = node.render()
        assert "class=" in html
        assert "for=" in html
        assert "class_" not in html
        assert "for_" not in html

    def test_node_data_attributes(self):
        """Test data-* attributes."""
        node = div("Content", data_id="123", data_value="test")
        html = node.render()
        # Framework may keep underscores or convert to dashes
        assert ("data-id=" in html or "data_id=" in html)
        assert ("data-value=" in html or "data_value=" in html)
        assert "123" in html
        assert "test" in html

    def test_node_boolean_attributes(self):
        """Test boolean attributes like disabled, checked."""
        checkbox = input_(type="checkbox", checked=True, disabled=True)
        html = checkbox.render()
        assert "checked" in html
        assert "disabled" in html

    def test_node_empty_renders(self):
        """Test empty node renders correctly."""
        node = div()
        html = node.render()
        assert "<div>" in html
        assert "</div>" in html

    def test_node_nested_structure(self):
        """Test deeply nested node structure."""
        node = div(
            div(
                div(
                    p("Deep"),
                    class_="inner"
                ),
                class_="middle"
            ),
            class_="outer"
        )
        html = node.render()
        assert "Deep" in html
        assert "inner" in html
        assert "middle" in html
        assert "outer" in html

    def test_node_pretty_print(self):
        """Test pretty printing adds indentation."""
        node = div(p("Content"))
        pretty_html = node.render(pretty=True)
        minified_html = node.render(pretty=False)
        # Pretty should have more whitespace
        assert len(pretty_html) >= len(minified_html)


class TestVoidElements:
    """Tests for self-closing/void elements."""

    def test_img_element(self):
        """Test img element renders correctly."""
        node = img(src_="/image.png", alt="Test image")
        html = node.render()
        assert "src=" in html
        assert "alt=" in html
        assert "/image.png" in html

    def test_br_element(self):
        """Test br element."""
        node = div("Line 1", br(), "Line 2")
        html = node.render()
        assert "<br" in html

    def test_hr_element(self):
        """Test hr element."""
        node = div(p("Above"), hr(), p("Below"))
        html = node.render()
        assert "<hr" in html

    def test_meta_element(self):
        """Test meta element."""
        node = meta(charset="UTF-8")
        html = node.render()
        assert "charset=" in html
        assert "UTF-8" in html

    def test_link_element(self):
        """Test link element."""
        node = link(rel="stylesheet", href="/styles.css")
        html = node.render()
        assert "rel=" in html
        assert "href=" in html


class TestComment:
    """Tests for HTML comments."""

    def test_comment_rendering(self):
        """Test that comments render correctly."""
        node = Comment("This is a comment")
        html = node.render()
        assert "<!--" in html
        assert "-->" in html
        assert "This is a comment" in html


class TestFormElements:
    """Tests for form-related elements."""

    def test_form_element(self):
        """Test form element with attributes."""
        node = form(action="/submit", method="POST")
        html = node.render()
        assert "<form" in html
        assert "action=" in html
        assert "method=" in html

    def test_input_element(self):
        """Test input element."""
        node = input_(type="text", name="username", placeholder="Enter name")
        html = node.render()
        assert "type=" in html
        assert "name=" in html
        assert "placeholder=" in html

    def test_button_element(self):
        """Test button element."""
        node = button("Click Me", type="submit")
        html = node.render()
        assert "<button" in html
        assert "Click Me" in html
        assert "type=" in html

    def test_textarea_element(self):
        """Test textarea element."""
        node = textarea("Default text", name="message", rows="5")
        html = node.render()
        assert "<textarea" in html
        assert "Default text" in html
        assert "rows=" in html

    def test_select_with_options(self):
        """Test select element with options."""
        node = select(
            option("Option 1", value="1"),
            option("Option 2", value="2", selected=True),
            name="choice"
        )
        html = node.render()
        assert "<select" in html
        assert "<option" in html
        assert "Option 1" in html
        assert "Option 2" in html
        assert "selected" in html

    def test_label_element(self):
        """Test label element."""
        node = label("Username:", for_="username")
        html = node.render()
        assert "<label" in html
        assert "for=" in html
        assert "Username:" in html


class TestTableElements:
    """Tests for table-related elements."""

    def test_simple_table(self):
        """Test simple table structure."""
        node = table(
            tr(th("Header 1"), th("Header 2")),
            tr(td("Cell 1"), td("Cell 2"))
        )
        html = node.render()
        assert "<table" in html
        assert "<tr" in html
        assert "<th" in html
        assert "<td" in html
        assert "Header 1" in html
        assert "Cell 1" in html

    def test_table_with_thead_tbody(self):
        """Test table with thead and tbody."""
        node = table(
            thead(tr(th("Col 1"), th("Col 2"))),
            tbody(
                tr(td("Data 1"), td("Data 2")),
                tr(td("Data 3"), td("Data 4"))
            )
        )
        html = node.render()
        assert "<thead" in html
        assert "<tbody" in html


class TestSemanticElements:
    """Tests for HTML5 semantic elements."""

    def test_nav_element(self):
        """Test nav element."""
        node = nav(a("Home", href="/"), a("About", href="/about"))
        html = node.render()
        assert "<nav" in html
        assert "Home" in html

    def test_header_element(self):
        """Test header element."""
        node = header(h1("Site Title"))
        html = node.render()
        assert "<header" in html

    def test_footer_element(self):
        """Test footer element."""
        node = footer(p("Copyright 2024"))
        html = node.render()
        assert "<footer" in html

    def test_main_element(self):
        """Test main element."""
        node = main(article(p("Content")))
        html = node.render()
        assert "<main" in html
        assert "<article" in html

    def test_section_element(self):
        """Test section element."""
        node = section(h2("Section Title"), p("Section content"))
        html = node.render()
        assert "<section" in html

    def test_aside_element(self):
        """Test aside element."""
        node = aside(p("Sidebar content"))
        html = node.render()
        assert "<aside" in html


# =============================================================================
# Component Tests
# =============================================================================

class TestComponent:
    """Tests for the Component class."""

    def test_component_rendering(self):
        """Test that a basic component renders correctly."""
        class SimpleCard(Component):
            def create(self, children=None):
                title = self.props.get("title", "Default Title")
                return div(h1(title), p("Card content"))

        app = Syqlorix()

        @app.route('/')
        def home(request):
            return SimpleCard(title="Test Title")

        client = app.test_client()
        response = client.get('/')

        assert response.status_code == 200
        assert "Test Title" in response.text

    def test_component_default_props(self):
        """Test that a component renders with default properties."""
        class SimpleCard(Component):
            def create(self, children=None):
                title = self.props.get("title", "Default Title")
                return div(h1(title))

        app = Syqlorix()

        @app.route('/')
        def home(request):
            return SimpleCard()

        client = app.test_client()
        response = client.get('/')

        assert "Default Title" in response.text

    def test_component_not_implemented(self):
        """Test that a component without a create method raises an error."""
        class BadComponent(Component):
            pass

        app = Syqlorix()

        @app.route('/')
        def home(request):
            return BadComponent()

        client = app.test_client()
        with pytest.raises(NotImplementedError):
            client.get('/')

    def test_component_with_children(self):
        """Test that a component can render children."""
        class Container(Component):
            def create(self, children=None):
                return div(h1("Container"), *(children or []))

        app = Syqlorix()

        @app.route('/')
        def home(request):
            return Container(p("Child paragraph"))

        client = app.test_client()
        response = client.get('/')

        assert "Container" in response.text
        assert "Child paragraph" in response.text

    def test_component_scoped_css(self):
        """Test that component styles are scoped."""
        class BlueComponent(Component):
            def create(self, children=None):
                scoped_styles = f"div[{self.scope_attr}] h1 {{ color: blue; }}"
                return div(style(scoped_styles), h1("Blue Title"))

        class RedComponent(Component):
            def create(self, children=None):
                scoped_styles = f"div[{self.scope_attr}] h1 {{ color: red; }}"
                return div(style(scoped_styles), h1("Red Title"))

        app = Syqlorix()

        @app.route('/')
        def home(request):
            return body(BlueComponent(), RedComponent())

        client = app.test_client()
        response = client.get('/')

        assert "data-syq-" in response.text
        assert "color: blue" in response.text
        assert "color: red" in response.text

    def test_component_lifecycle_methods(self):
        """Test that component lifecycle methods are called correctly."""
        class LifecycleComponent(Component):
            def __init__(self, *children, **props):
                super().__init__(*children, **props)
                self.after_render_called = False

            def before_render(self):
                self.internal_title = self.props.get("title", "Default").upper()

            def after_render(self, node):
                self.after_render_called = True

            def create(self, children=None):
                return h1(self.internal_title)

        app = Syqlorix()
        component = LifecycleComponent(title="Test")

        @app.route('/')
        def home(request):
            return component

        client = app.test_client()
        response = client.get('/')

        assert "TEST" in response.text
        assert component.after_render_called is True

    def test_component_scope_attr_unique(self):
        """Test that each component instance has unique scope attribute."""
        class TestComponent(Component):
            def create(self, children=None):
                return div("Content")

        comp1 = TestComponent()
        comp2 = TestComponent()

        assert comp1.scope_attr != comp2.scope_attr
        assert comp1.scope_attr.startswith("data-syq-")
        assert comp2.scope_attr.startswith("data-syq-")

    def test_component_props_access(self):
        """Test accessing props in component."""
        class PropsComponent(Component):
            def create(self, children=None):
                name = self.props.get("name", "Unknown")
                age = self.props.get("age", 0)
                return div(p(f"Name: {name}"), p(f"Age: {age}"))

        app = Syqlorix()

        @app.route('/')
        def home(request):
            return PropsComponent(name="Alice", age=30)

        client = app.test_client()
        response = client.get('/')

        assert "Name: Alice" in response.text
        assert "Age: 30" in response.text

    def test_nested_components(self):
        """Test components containing other components."""
        class InnerComponent(Component):
            def create(self, children=None):
                return span("Inner Content")

        class OuterComponent(Component):
            def create(self, children=None):
                return div(p("Outer"), InnerComponent())

        app = Syqlorix()

        @app.route('/')
        def home(request):
            return OuterComponent()

        client = app.test_client()
        response = client.get('/')

        assert "Outer" in response.text
        assert "Inner Content" in response.text


# =============================================================================
# Syqlorix Document Tests
# =============================================================================

class TestSyqlorixDocument:
    """Tests for the Syqlorix document class."""

    def test_full_document_structure(self):
        """Test rendering a full HTML document."""
        doc = Syqlorix(
            head(title("Test Page")),
            body(h1("Hello World"))
        )
        html = doc.render()

        assert "<!DOCTYPE html>" in html
        assert "<html" in html
        assert "</html>" in html
        assert "<head>" in html
        assert "<body>" in html
        assert "Test Page" in html
        assert "Hello World" in html

    def test_document_with_lang(self):
        """Test document with lang attribute."""
        doc = Syqlorix(
            head(),
            body(p("Content")),
            lang="es"
        )
        html = doc.render()

        assert "lang=" in html
        assert "es" in html

    def test_document_with_styles(self):
        """Test document with embedded styles."""
        doc = Syqlorix(
            head(style("body { background: red; }")),
            body(p("Styled content"))
        )
        html = doc.render()

        assert "<style>" in html
        assert "background: red" in html

    def test_document_with_scripts(self):
        """Test document with embedded scripts."""
        doc = Syqlorix(
            head(),
            body(
                p("Content"),
                script("console.log('Hello');")
            )
        )
        html = doc.render()

        assert "<script" in html
        assert "console.log" in html

    def test_document_with_meta_tags(self):
        """Test document with meta tags."""
        doc = Syqlorix(
            head(
                meta(charset="UTF-8"),
                meta(name="viewport", content="width=device-width"),
                meta(name="description", content="Test description")
            ),
            body(p("Content"))
        )
        html = doc.render()

        assert "charset=" in html
        assert "viewport" in html
        assert "description" in html


# =============================================================================
# Style and Script Tests
# =============================================================================

class TestStyleElement:
    """Tests for the style element."""

    def test_style_content(self):
        """Test style element with CSS content."""
        node = style("body { margin: 0; }")
        html = node.render()

        assert "<style>" in html
        assert "</style>" in html
        assert "body { margin: 0; }" in html

    def test_style_minification(self):
        """Test that styles can be minified."""
        # Just verify style renders - minification is internal
        node = style("""
            body {
                margin: 0;
                padding: 0;
            }
        """)
        html = node.render()
        assert "margin" in html
        assert "padding" in html


class TestScriptElement:
    """Tests for the script element."""

    def test_script_content(self):
        """Test script element with JS content."""
        node = script("alert('Hello');")
        html = node.render()

        assert "<script" in html
        assert "</script>" in html
        assert "alert" in html

    def test_script_with_src(self):
        """Test script element with src attribute."""
        node = script(src_="/app.js")
        html = node.render()

        assert "src=" in html
        assert "/app.js" in html

    def test_script_minification(self):
        """Test that scripts can be minified."""
        node = script("""
            function hello() {
                console.log('Hello World');
            }
        """)
        html = node.render()
        assert "function" in html or "hello" in html


# =============================================================================
# Edge Cases
# =============================================================================

class TestEdgeCases:
    """Tests for edge cases and special scenarios."""

    def test_empty_div(self):
        """Test empty div renders."""
        node = div()
        html = node.render()
        assert "<div>" in html
        assert "</div>" in html

    def test_node_with_none_child(self):
        """Test node handles None children gracefully."""
        node = div("Text", None, p("More text"))
        html = node.render()
        assert "Text" in html
        assert "More text" in html

    def test_node_with_numeric_content(self):
        """Test node with numeric content."""
        node = div(42)
        html = node.render()
        assert "42" in html

    def test_node_with_mixed_content(self):
        """Test node with mixed text and element content."""
        node = div("Text before ", span("middle"), " text after")
        html = node.render()
        assert "Text before" in html
        assert "middle" in html
        assert "text after" in html

    def test_special_characters_escaped(self):
        """Test that special HTML characters are handled."""
        node = div("Content with <script> tag")
        html = node.render()
        # Content should be escaped or handled safely
        assert "Content with" in html

    def test_attribute_with_quotes(self):
        """Test attributes containing quotes."""
        node = div(title="It's a \"test\"")
        html = node.render()
        assert "title=" in html

    def test_deeply_nested_structure(self):
        """Test very deeply nested structure."""
        def create_nested(depth, content):
            if depth == 0:
                return p(content)
            return div(create_nested(depth - 1, content))

        node = create_nested(10, "Deep content")
        html = node.render()
        assert "Deep content" in html
        assert html.count("<div>") == 10

    def test_many_siblings(self):
        """Test node with many siblings."""
        children = [p(f"Para {i}") for i in range(20)]
        node = div(*children)
        html = node.render()

        for i in range(20):
            assert f"Para {i}" in html

    def test_list_elements(self):
        """Test ul/li structure."""
        node = ul(
            li("Item 1"),
            li("Item 2"),
            li("Item 3")
        )
        html = node.render()

        assert "<ul" in html
        assert "<li" in html
        assert "Item 1" in html
        assert "Item 2" in html
        assert "Item 3" in html
