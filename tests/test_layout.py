"""
Tests for the Layout template inheritance system.

Tests cover:
- Basic layout rendering
- Section overrides (header, footer, styles, scripts)
- Nested/inherited layouts
- Lifecycle hooks (before_render, after_render)
- Style and script inheritance
- Body attribute merging
- Custom body wrappers
"""

import pytest
from syqlorix.core import (
    Syqlorix, Component, Node,
    div, h1, h2, p, nav, a, main, footer as footer_tag, header as header_tag,
    head, body, style, script, meta, title, span, ul, li, section
)
from syqlorix.layout import Layout, LayoutError


class TestBasicLayout:
    """Tests for basic Layout functionality."""

    def test_layout_extends_component(self):
        """Layout should be a subclass of Component."""
        assert issubclass(Layout, Component)

    def test_layout_renders_html_document(self):
        """Layout should render a complete HTML document."""
        layout = Layout(title="Test Page")
        html = layout.render()

        assert "<!DOCTYPE html>" in html
        assert "<html" in html
        assert "<head>" in html
        assert "<body>" in html
        assert "</html>" in html

    def test_layout_renders_title(self):
        """Layout should render the title from props."""
        layout = Layout(title="My Page Title")
        html = layout.render()

        assert "<title>" in html
        assert "My Page Title" in html

    def test_layout_renders_meta_charset(self):
        """Layout should render meta charset tag."""
        layout = Layout(charset="UTF-8")
        html = layout.render()

        assert "charset='UTF-8'" in html or 'charset="UTF-8"' in html

    def test_layout_renders_meta_description(self):
        """Layout should render meta description when provided."""
        layout = Layout(meta_description="A test page description")
        html = layout.render()

        assert "name='description'" in html or 'name="description"' in html
        assert "A test page description" in html

    def test_layout_renders_lang_attribute(self):
        """Layout should render html lang attribute."""
        layout = Layout(lang="es")
        html = layout.render()

        assert "lang='es'" in html or 'lang="es"' in html

    def test_layout_renders_children_in_main(self):
        """Layout should render children inside a main element by default."""
        layout = Layout(
            h1("Welcome"),
            p("Hello world"),
            title="Test"
        )
        html = layout.render()

        assert "<main>" in html
        assert "Welcome" in html
        assert "Hello world" in html


class TestLayoutSections:
    """Tests for overridable layout sections."""

    def test_styles_override(self):
        """Custom styles should be rendered in a style tag."""
        class StyledLayout(Layout):
            def styles(self):
                return "body { background: red; }"

        layout = StyledLayout()
        html = layout.render()

        assert "<style>" in html
        # CSS may be minified, so check for key parts
        assert "background" in html and "red" in html

    def test_scripts_override(self):
        """Custom scripts should be rendered in a script tag."""
        class ScriptedLayout(Layout):
            def scripts(self):
                return "console.log('Hello');"

        layout = ScriptedLayout()
        html = layout.render()

        assert "<script" in html
        assert "console.log('Hello');" in html

    def test_header_override(self):
        """Custom header should be rendered before main content."""
        class HeaderLayout(Layout):
            def header(self):
                return header_tag(nav(a("Home", href="/")))

        layout = HeaderLayout(p("Content"))
        html = layout.render()

        assert "<header>" in html
        assert "<nav>" in html
        assert "Home" in html

    def test_footer_override(self):
        """Custom footer should be rendered after main content."""
        class FooterLayout(Layout):
            def footer(self):
                return footer_tag(p("Copyright 2024"))

        layout = FooterLayout(p("Content"))
        html = layout.render()

        assert "<footer>" in html
        assert "Copyright 2024" in html

    def test_body_attrs_override(self):
        """Custom body attributes should be applied."""
        class AttrsLayout(Layout):
            def body_attrs(self):
                return {"class": "dark-theme", "data-page": "home"}

        layout = AttrsLayout()
        html = layout.render()

        assert "dark-theme" in html
        assert "data-page" in html and "home" in html

    def test_body_wrapper_override(self):
        """Custom body wrapper should wrap content."""
        class WrapperLayout(Layout):
            def body_wrapper(self, content):
                return div(*content, class_="container")

        layout = WrapperLayout(h1("Title"))
        html = layout.render()

        assert "container" in html
        assert "<main>" not in html  # Default main should not appear

    def test_head_content_override(self):
        """Custom head content should be included."""
        class CustomHeadLayout(Layout):
            def head_content(self):
                return [
                    meta(charset="UTF-8"),
                    meta(name="viewport", content="width=device-width"),
                    title("Custom Title")
                ]

        layout = CustomHeadLayout()
        html = layout.render()

        assert "viewport" in html
        assert "Custom Title" in html


class TestNestedLayouts:
    """Tests for nested layout inheritance."""

    def test_nested_layout_inherits_styles(self):
        """Child layout should inherit parent styles automatically."""
        class ParentLayout(Layout):
            def styles(self):
                return "body { font-family: sans-serif; }"

        class ChildLayout(ParentLayout):
            parent = ParentLayout

            def styles(self):
                return ".child { color: blue; }"

        layout = ChildLayout()
        html = layout.render()

        # Both parent and child styles should be present (CSS may be minified)
        assert "font-family" in html and "sans-serif" in html
        assert "color" in html and "blue" in html

    def test_nested_layout_inherits_scripts(self):
        """Child layout should inherit parent scripts automatically."""
        class ParentLayout(Layout):
            def scripts(self):
                return "var parentVar = true;"

        class ChildLayout(ParentLayout):
            parent = ParentLayout

            def scripts(self):
                return "var childVar = true;"

        layout = ChildLayout()
        html = layout.render()

        # JS may be minified, check for variable names
        assert "parentVar" in html
        assert "childVar" in html

    def test_nested_layout_inherits_header(self):
        """Child layout should inherit parent header if not overridden."""
        class ParentLayout(Layout):
            def header(self):
                return header_tag(nav("Parent Nav"))

        class ChildLayout(ParentLayout):
            parent = ParentLayout
            # Not overriding header - should inherit

        layout = ChildLayout()
        html = layout.render()

        assert "Parent Nav" in html

    def test_nested_layout_overrides_header(self):
        """Child layout can override parent header."""
        class ParentLayout(Layout):
            def header(self):
                return header_tag(nav("Parent Nav"))

        class ChildLayout(ParentLayout):
            parent = ParentLayout

            def header(self):
                return header_tag(nav("Child Nav"))

        layout = ChildLayout()
        html = layout.render()

        assert "Child Nav" in html
        assert "Parent Nav" not in html

    def test_nested_layout_inherits_footer(self):
        """Child layout should inherit parent footer if not overridden."""
        class ParentLayout(Layout):
            def footer(self):
                return footer_tag("Parent Footer")

        class ChildLayout(ParentLayout):
            parent = ParentLayout

        layout = ChildLayout()
        html = layout.render()

        assert "Parent Footer" in html

    def test_three_level_inheritance(self):
        """Styles should be inherited through multiple levels."""
        class RootLayout(Layout):
            def styles(self):
                return ".root { color: red; }"

        class MiddleLayout(RootLayout):
            parent = RootLayout

            def styles(self):
                return ".middle { color: green; }"

        class LeafLayout(MiddleLayout):
            parent = MiddleLayout

            def styles(self):
                return ".leaf { color: blue; }"

        layout = LeafLayout()
        html = layout.render()

        # CSS may be minified
        assert ".root" in html and "red" in html
        assert ".middle" in html and "green" in html
        assert ".leaf" in html and "blue" in html

    def test_body_attrs_merged_in_inheritance(self):
        """Body attributes should be merged from parent to child."""
        class ParentLayout(Layout):
            def body_attrs(self):
                return {"class": "parent-class", "data-parent": "yes"}

        class ChildLayout(ParentLayout):
            parent = ParentLayout

            def body_attrs(self):
                return {"class": "child-class", "data-child": "yes"}

        layout = ChildLayout()
        html = layout.render()

        # Child class should override parent class
        assert "child-class" in html
        # Parent's data-parent should be present
        assert "data-parent" in html
        # Child's data-child should be present
        assert "data-child" in html

    def test_viewport_meta_tag_included(self):
        """Layout should include viewport meta tag by default."""
        layout = Layout()
        html = layout.render()

        assert "viewport" in html
        assert "width=device-width" in html


class TestLayoutLifecycle:
    """Tests for layout lifecycle hooks."""

    def test_before_render_called(self):
        """before_render should be called before rendering."""
        class LifecycleLayout(Layout):
            def __init__(self, *args, **kwargs):
                super().__init__(*args, **kwargs)
                self.setup_value = None

            def before_render(self):
                super().before_render()
                self.setup_value = "initialized"

            def styles(self):
                return f".test {{ content: '{self.setup_value}'; }}"

        layout = LifecycleLayout()
        html = layout.render()

        assert layout._lifecycle_state['before_render_called'] is True
        assert "initialized" in html

    def test_after_render_called(self):
        """after_render should be called after rendering."""
        class LifecycleLayout(Layout):
            def __init__(self, *args, **kwargs):
                super().__init__(*args, **kwargs)
                self.cleanup_called = False

            def after_render(self, node):
                super().after_render(node)
                self.cleanup_called = True

        layout = LifecycleLayout()
        layout.render()

        assert layout._lifecycle_state['after_render_called'] is True
        assert layout.cleanup_called is True

    def test_lifecycle_order_in_nested_layouts(self):
        """Lifecycle hooks should be called in correct order for nested layouts."""
        call_order = []

        class ParentLayout(Layout):
            def before_render(self):
                call_order.append("parent_before")

            def after_render(self, node):
                call_order.append("parent_after")

        class ChildLayout(ParentLayout):
            parent = ParentLayout

            def before_render(self):
                call_order.append("child_before")

            def after_render(self, node):
                call_order.append("child_after")

        layout = ChildLayout()
        layout.render()

        # before_render: parent -> child
        # after_render: child -> parent
        assert call_order == ["parent_before", "child_before", "child_after", "parent_after"]

    def test_create_called(self):
        """create method should be called during render."""
        layout = Layout()
        layout.render()

        assert layout._lifecycle_state['create_called'] is True

    def test_before_render_can_modify_props(self):
        """before_render can be used to modify props before rendering."""
        class ModifyingLayout(Layout):
            def before_render(self):
                super().before_render()
                # Modify title based on some logic
                if not self._title:
                    self._title = "Default Title"

        layout = ModifyingLayout()
        html = layout.render()

        assert "Default Title" in html


class TestLayoutWithRoutes:
    """Tests for Layout usage with Syqlorix routes."""

    def test_layout_in_route(self):
        """Layout should work correctly when returned from a route."""
        class AppLayout(Layout):
            def header(self):
                return header_tag(nav(a("Home", href="/")))

            def footer(self):
                return footer_tag(p("Footer"))

        app = Syqlorix()

        @app.route('/')
        def home(request):
            return AppLayout(
                h1("Welcome"),
                p("Home page content"),
                title="Home"
            )

        client = app.test_client()
        response = client.get('/')

        assert response.status_code == 200
        assert "Welcome" in response.text
        assert "Home page content" in response.text
        assert "<header>" in response.text
        assert "<footer>" in response.text

    def test_nested_layout_in_route(self):
        """Nested layouts should work correctly in routes."""
        class BaseLayout(Layout):
            def styles(self):
                return "body { margin: 0; }"

            def header(self):
                return header_tag(nav("Site Nav"))

        class BlogLayout(BaseLayout):
            parent = BaseLayout

            def styles(self):
                return ".blog { padding: 1rem; }"

        app = Syqlorix()

        @app.route('/blog')
        def blog(request):
            return BlogLayout(
                h1("Blog Post"),
                title="Blog"
            )

        client = app.test_client()
        response = client.get('/blog')

        assert response.status_code == 200
        assert "body { margin: 0; }" in response.text
        assert ".blog { padding: 1rem; }" in response.text
        assert "Site Nav" in response.text


class TestLayoutEdgeCases:
    """Tests for edge cases and special scenarios."""

    def test_empty_layout(self):
        """Layout with no overrides should still render valid HTML."""
        layout = Layout()
        html = layout.render()

        assert "<!DOCTYPE html>" in html
        assert "<html" in html
        assert "<body>" in html

    def test_layout_with_no_children(self):
        """Layout with no children should render empty main."""
        layout = Layout(title="Empty")
        html = layout.render()

        assert "<main>" in html
        assert "</main>" in html

    def test_layout_with_multiple_children(self):
        """Layout should render multiple children."""
        layout = Layout(
            h1("Title"),
            p("Para 1"),
            p("Para 2"),
            div(span("Nested")),
            title="Multi"
        )
        html = layout.render()

        assert "Title" in html
        assert "Para 1" in html
        assert "Para 2" in html
        assert "Nested" in html

    def test_layout_preserves_node_attributes(self):
        """Layout should preserve attributes on child nodes."""
        layout = Layout(
            div("Content", class_="my-class", id="my-id"),
            title="Test"
        )
        html = layout.render()

        assert "my-class" in html
        assert "my-id" in html

    def test_layout_chain_with_no_parent_defined(self):
        """Layout without parent attribute should work normally."""
        class SimpleLayout(Layout):
            def styles(self):
                return ".simple { color: red; }"

        layout = SimpleLayout()
        chain = layout._get_layout_chain()

        assert len(chain) == 1
        assert chain[0] == SimpleLayout

    def test_layout_with_none_returning_sections(self):
        """Layout should handle sections that return None."""
        class NoneLayout(Layout):
            def header(self):
                return None

            def footer(self):
                return None

            def styles(self):
                return ""

            def scripts(self):
                return ""

        layout = NoneLayout()
        html = layout.render()

        assert "<header>" not in html
        assert "<footer>" not in html
        assert "<style>" not in html
        assert html.count("<script") == 0  # No script tags

    def test_layout_scope_attribute(self):
        """Layout should have a unique scope attribute."""
        layout1 = Layout()
        layout2 = Layout()

        assert layout1.scope_attr != layout2.scope_attr
        assert layout1.scope_attr.startswith("data-syq-")


class TestViewportConfiguration:
    """Tests for viewport meta tag configuration."""

    def test_default_viewport_included(self):
        """Default viewport should be included."""
        layout = Layout()
        html = layout.render()

        assert "viewport" in html
        assert "width=device-width" in html

    def test_custom_viewport(self):
        """Custom viewport should be used when provided."""
        layout = Layout(viewport="width=500, initial-scale=2.0")
        html = layout.render()

        assert "width=500" in html
        assert "initial-scale=2.0" in html

    def test_viewport_disabled_with_none(self):
        """Viewport should not be included when set to None."""
        layout = Layout(viewport=None)
        html = layout.render()

        assert "viewport" not in html

    def test_viewport_disabled_with_empty_string(self):
        """Viewport should not be included when set to empty string."""
        layout = Layout(viewport="")
        html = layout.render()

        # Should not have viewport meta tag
        assert html.count("viewport") == 0


class TestMaxDepthProtection:
    """Tests for maximum inheritance depth protection."""

    def test_max_depth_error_message(self):
        """Exceeding max depth should raise LayoutError with helpful message."""
        from syqlorix.layout import MAX_INHERITANCE_DEPTH

        # Create a very deep chain manually by manipulating parent attributes
        class DeepLayout(Layout):
            pass

        # Create a chain that exceeds max depth
        current = DeepLayout
        for i in range(MAX_INHERITANCE_DEPTH + 5):
            new_class = type(f"Layout{i}", (Layout,), {"parent": current})
            current = new_class

        with pytest.raises(LayoutError) as exc_info:
            current()

        assert "depth" in str(exc_info.value).lower() or "maximum" in str(exc_info.value).lower()

    def test_reasonable_depth_works(self):
        """Reasonable inheritance depth should work fine."""
        class L1(Layout):
            def styles(self):
                return ".l1 {}"

        class L2(L1):
            parent = L1
            def styles(self):
                return ".l2 {}"

        class L3(L2):
            parent = L2
            def styles(self):
                return ".l3 {}"

        class L4(L3):
            parent = L3
            def styles(self):
                return ".l4 {}"

        class L5(L4):
            parent = L4
            def styles(self):
                return ".l5 {}"

        # Should work fine
        layout = L5()
        html = layout.render()

        assert ".l1" in html
        assert ".l5" in html


class TestLayoutValidation:
    """Tests for layout inheritance validation."""

    def test_invalid_parent_type_raises_error(self):
        """Setting parent to non-Layout type should raise LayoutError."""
        class InvalidLayout(Layout):
            parent = "not a class"

        with pytest.raises(LayoutError) as exc_info:
            InvalidLayout()

        assert "invalid parent" in str(exc_info.value).lower()

    def test_invalid_parent_non_layout_class_raises_error(self):
        """Setting parent to a class that's not a Layout should raise LayoutError."""
        class NotALayout:
            pass

        class InvalidLayout(Layout):
            parent = NotALayout

        with pytest.raises(LayoutError) as exc_info:
            InvalidLayout()

        assert "invalid parent" in str(exc_info.value).lower()

    def test_circular_inheritance_raises_error(self):
        """Circular inheritance should raise LayoutError."""
        # Create a circular reference manually
        class LayoutA(Layout):
            pass

        class LayoutB(Layout):
            parent = LayoutA

        # Create circular reference
        LayoutA.parent = LayoutB

        with pytest.raises(LayoutError) as exc_info:
            LayoutA()

        assert "circular" in str(exc_info.value).lower()

    def test_valid_parent_layout_passes_validation(self):
        """Valid Layout subclass parent should pass validation."""
        class ParentLayout(Layout):
            pass

        class ChildLayout(Layout):
            parent = ParentLayout

        # Should not raise
        layout = ChildLayout()
        assert layout is not None

    def test_direct_layout_parent_passes_validation(self):
        """Using Layout itself as parent should pass validation."""
        class ChildLayout(Layout):
            parent = Layout

        # Should not raise
        layout = ChildLayout()
        assert layout is not None


class TestLayoutInheritanceHelpers:
    """Tests for internal inheritance helper methods."""

    def test_collect_styles_gathers_from_chain(self):
        """_collect_styles should gather styles from entire chain."""
        class A(Layout):
            def styles(self):
                return ".a {}"

        class B(A):
            parent = A

            def styles(self):
                return ".b {}"

        class C(B):
            parent = B

            def styles(self):
                return ".c {}"

        layout = C()
        all_styles = layout._collect_styles()

        assert ".a {}" in all_styles
        assert ".b {}" in all_styles
        assert ".c {}" in all_styles

    def test_resolve_section_returns_child_first(self):
        """_resolve_section should return child's implementation first."""
        class ParentLayout(Layout):
            def header(self):
                return div("Parent Header")

        class ChildLayout(ParentLayout):
            parent = ParentLayout

            def header(self):
                return div("Child Header")

        layout = ChildLayout()
        result = layout._resolve_section('header')

        html = result.render()
        assert "Child Header" in html
        assert "Parent Header" not in html

    def test_resolve_section_falls_back_to_parent(self):
        """_resolve_section should fall back to parent if child returns None."""
        class ParentLayout(Layout):
            def header(self):
                return div("Parent Header")

        class ChildLayout(ParentLayout):
            parent = ParentLayout
            # header not defined, should inherit

        layout = ChildLayout()
        result = layout._resolve_section('header')

        html = result.render()
        assert "Parent Header" in html
