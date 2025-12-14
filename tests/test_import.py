"""
Tests for Syqlorix package imports and exports.
"""

import pytest


class TestPackageImport:
    """Tests for importing the syqlorix package."""

    def test_package_can_be_imported(self):
        """Test that the syqlorix package can be imported."""
        import syqlorix
        assert syqlorix is not None

    def test_core_classes_importable(self):
        """Test that core classes can be imported."""
        from syqlorix import Syqlorix, Component, Node
        assert Syqlorix is not None
        assert Component is not None
        assert Node is not None

    def test_layout_importable(self):
        """Test that Layout can be imported."""
        from syqlorix import Layout, LayoutError
        assert Layout is not None
        assert LayoutError is not None

    def test_layout_from_module(self):
        """Test importing Layout from its module."""
        from syqlorix.layout import Layout, LayoutError, MAX_INHERITANCE_DEPTH
        assert Layout is not None
        assert LayoutError is not None
        assert isinstance(MAX_INHERITANCE_DEPTH, int)


class TestHTMLElementImports:
    """Tests for importing HTML element functions."""

    def test_common_elements_importable(self):
        """Test that common HTML elements can be imported."""
        from syqlorix import (
            div, p, span, a, h1, h2, h3, h4, h5, h6,
            ul, li, ol, img, br, hr
        )
        assert div is not None
        assert p is not None
        assert span is not None
        assert a is not None
        assert h1 is not None

    def test_structural_elements_importable(self):
        """Test that structural elements can be imported."""
        from syqlorix import (
            head, body, style, script, meta, title, link
        )
        assert head is not None
        assert body is not None
        assert style is not None
        assert script is not None

    def test_form_elements_importable(self):
        """Test that form elements can be imported."""
        from syqlorix import (
            form, input_, button, label, textarea, select, option
        )
        assert form is not None
        assert input_ is not None
        assert button is not None

    def test_semantic_elements_importable(self):
        """Test that HTML5 semantic elements can be imported."""
        from syqlorix import (
            nav, header, footer, main, section, article, aside
        )
        assert nav is not None
        assert header is not None
        assert footer is not None
        assert main is not None
        assert section is not None
        assert article is not None
        assert aside is not None

    def test_table_elements_importable(self):
        """Test that table elements can be imported."""
        from syqlorix import (
            table, tr, td, th, thead, tbody, tfoot
        )
        assert table is not None
        assert tr is not None
        assert td is not None
        assert th is not None


class TestUtilityImports:
    """Tests for importing utility classes and functions."""

    def test_request_importable(self):
        """Test that Request can be imported."""
        from syqlorix import Request
        assert Request is not None

    def test_blueprint_importable(self):
        """Test that Blueprint can be imported."""
        from syqlorix import Blueprint
        assert Blueprint is not None

    def test_redirect_importable(self):
        """Test that redirect can be imported."""
        from syqlorix import redirect
        assert redirect is not None
        assert callable(redirect)

    def test_comment_importable(self):
        """Test that Comment can be imported."""
        from syqlorix import Comment
        assert Comment is not None

    def test_doc_instance_importable(self):
        """Test that doc instance can be imported."""
        from syqlorix import doc
        assert doc is not None


class TestImportConsistency:
    """Tests for import consistency between modules."""

    def test_layout_same_from_both_paths(self):
        """Test that Layout is the same whether imported from syqlorix or syqlorix.layout."""
        from syqlorix import Layout as Layout1
        from syqlorix.layout import Layout as Layout2
        assert Layout1 is Layout2

    def test_core_classes_from_both_paths(self):
        """Test that core classes are the same from both import paths."""
        from syqlorix import Syqlorix, Component, Node
        from syqlorix.core import Syqlorix as S2, Component as C2, Node as N2

        assert Syqlorix is S2
        assert Component is C2
        assert Node is N2


class TestImportAllElements:
    """Tests for importing a comprehensive set of elements."""

    def test_all_common_elements(self):
        """Test importing all commonly used elements."""
        from syqlorix import (
            # Document structure
            Syqlorix, head, body, style, script, meta, title, link,
            # Text content
            div, p, span, h1, h2, h3, h4, h5, h6,
            blockquote, pre, code, em, strong, i, b, u, s,
            # Lists
            ul, ol, li, dl, dt, dd,
            # Links and media
            a, img, video, audio, source, picture,
            # Tables
            table, tr, td, th, thead, tbody, tfoot, caption,
            # Forms
            form, input_, button, label, textarea, select, option, optgroup, fieldset, legend,
            # Semantic
            nav, header, footer, main, section, article, aside, figure, figcaption,
            # Other
            br, hr, iframe, canvas, details, summary, dialog
        )

        # Just verify they're all callable or classes
        elements = [
            div, p, span, h1, h2, h3, h4, h5, h6,
            ul, ol, li, a, img, table, tr, td, th,
            form, input_, button, nav, header, footer
        ]

        for elem in elements:
            assert callable(elem) or isinstance(elem, type)


class TestSubclassRelationships:
    """Tests for verifying class hierarchy."""

    def test_component_is_node_subclass(self):
        """Test that Component is a subclass of Node."""
        from syqlorix import Component, Node
        assert issubclass(Component, Node)

    def test_layout_is_component_subclass(self):
        """Test that Layout is a subclass of Component."""
        from syqlorix import Layout, Component
        assert issubclass(Layout, Component)

    def test_syqlorix_is_node_subclass(self):
        """Test that Syqlorix is a subclass of Node."""
        from syqlorix import Syqlorix, Node
        assert issubclass(Syqlorix, Node)


class TestPluginImports:
    """Tests for plugin-related imports."""

    def test_plugin_class_importable(self):
        """Test that Plugin class can be imported."""
        from syqlorix import Plugin
        assert Plugin is not None

    def test_plugins_importable(self):
        """Test that plugins can be imported."""
        from syqlorix import plugins
        assert plugins is not None
        # plugins may be a list or dict depending on implementation
        assert isinstance(plugins, (dict, list))


class TestNoImportErrors:
    """Tests to ensure no import errors occur."""

    def test_import_star_works(self):
        """Test that 'from syqlorix import *' works without errors."""
        # This test verifies __all__ is properly defined
        import syqlorix
        all_exports = getattr(syqlorix, '__all__', None)
        # Even if __all__ is defined in core, we should be able to access common exports
        assert hasattr(syqlorix, 'Syqlorix')
        assert hasattr(syqlorix, 'div')
        assert hasattr(syqlorix, 'Layout')

    def test_repeated_imports(self):
        """Test that repeated imports don't cause issues."""
        for _ in range(5):
            from syqlorix import Syqlorix, div, Layout
            assert Syqlorix is not None
            assert div is not None
            assert Layout is not None

    def test_import_in_function(self):
        """Test importing inside a function."""
        def create_app():
            from syqlorix import Syqlorix, div, h1
            app = Syqlorix()

            @app.route('/')
            def home(request):
                return div(h1("Hello"))

            return app

        app = create_app()
        assert app is not None
