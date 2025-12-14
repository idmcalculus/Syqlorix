"""
Layout module for Syqlorix template inheritance system.

Provides the Layout class for creating reusable page structures with
nested inheritance, automatic style/script combining, and lifecycle hooks.
"""

from .core import Component, Node, Syqlorix, head, body, style, script, meta, title, main


# Maximum allowed inheritance depth to prevent pathological chains
MAX_INHERITANCE_DEPTH = 50


class LayoutError(Exception):
    """Exception raised for Layout configuration errors."""
    pass


class Layout(Component):
    """
    Base class for creating reusable page layouts with template inheritance.

    Layouts define a reusable page structure with overridable sections:
    - head_content(): Meta tags, title, and other head elements
    - styles(): CSS styles for the layout
    - scripts(): JavaScript for the layout
    - header(): Page header/navigation section
    - footer(): Page footer section
    - body_attrs(): Attributes for the body element
    - body_wrapper(): Custom wrapper for main content

    Child content is rendered in the main content area via the slot.

    Nested Layout Support:
        Layouts can extend other layouts by setting the `parent` class attribute.
        Styles and scripts are automatically inherited from parent layouts.
        Header and footer sections fall back to parent's implementation if not overridden.

    Example:
        class BaseLayout(Layout):
            def styles(self):
                return 'body { font-family: sans-serif; }'

            def header(self):
                return nav(a("Home", href="/"))

        class BlogLayout(BaseLayout):
            parent = BaseLayout

            def styles(self):
                # Only define blog-specific styles
                # Parent styles are automatically included
                return '.blog-post { padding: 2rem; }'

        @doc.route('/')
        def home(request):
            return BlogLayout(
                h1("Welcome"),
                p("Content here"),
                title="My Page"
            )
    """

    # Class attribute for nested layout inheritance
    parent = None

    def __init__(self, *children, **props):
        super().__init__(*children, **props)
        self._title = props.get('title', '')
        self._meta_description = props.get('meta_description', '')
        self._meta_charset = props.get('charset', 'UTF-8')
        self._lang = props.get('lang', 'en')
        self._viewport = props.get('viewport', 'width=device-width, initial-scale=1.0')

        # Track lifecycle state for debugging/testing
        self._lifecycle_state = {
            'before_render_called': False,
            'after_render_called': False,
            'create_called': False
        }

        # Validate inheritance configuration
        self._validate_inheritance()

    def _validate_inheritance(self):
        """
        Validates the layout inheritance configuration.

        Raises:
            LayoutError: If parent is not a valid Layout subclass, if
                        circular inheritance is detected, or if the
                        inheritance chain exceeds MAX_INHERITANCE_DEPTH.
        """
        if self.parent is None:
            return

        # Check that parent is a valid Layout subclass
        if self.parent is Layout:
            return  # Direct inheritance from Layout is fine

        if not isinstance(self.parent, type) or not issubclass(self.parent, Layout):
            raise LayoutError(
                f"Layout '{self.__class__.__name__}' has invalid parent: "
                f"'{self.parent}'. Parent must be a Layout subclass."
            )

        # Check for circular inheritance and max depth
        seen = {self.__class__}
        current = self.parent
        depth = 1

        while current is not None and current is not Layout:
            if depth > MAX_INHERITANCE_DEPTH:
                raise LayoutError(
                    f"Layout '{self.__class__.__name__}' exceeds maximum inheritance "
                    f"depth of {MAX_INHERITANCE_DEPTH}. This may indicate a "
                    f"pathological inheritance chain."
                )

            if current in seen:
                chain = " -> ".join(cls.__name__ for cls in seen)
                raise LayoutError(
                    f"Circular inheritance detected in layout '{self.__class__.__name__}': "
                    f"{chain} -> {current.__name__}"
                )

            seen.add(current)
            current = getattr(current, 'parent', None)
            depth += 1

    def _get_layout_chain(self):
        """
        Returns the chain of layout classes from root to current.

        Returns:
            list: List of Layout classes from root parent to current class.
        """
        chain = []
        current = self.__class__
        depth = 0

        while current is not None and current is not Layout:
            if depth > MAX_INHERITANCE_DEPTH:
                raise LayoutError(
                    f"Layout chain exceeds maximum depth of {MAX_INHERITANCE_DEPTH}."
                )
            chain.append(current)
            current = getattr(current, 'parent', None)
            depth += 1

        return list(reversed(chain))

    def _class_defines_method(self, cls, method_name):
        """
        Checks if a class defines its own version of a method (not inherited).

        Args:
            cls: The class to check.
            method_name: Name of the method.

        Returns:
            bool: True if the class defines the method itself.
        """
        # Check if the method is defined directly on this class
        for klass in cls.__mro__:
            if klass is Layout or klass is Component:
                # Stop at Layout/Component - we only want user-defined overrides
                break
            if method_name in vars(klass):
                return klass is cls
        return False

    def _call_method_on_class(self, cls, method_name, *args):
        """
        Calls a method as defined on a specific class.

        Args:
            cls: The class whose method implementation to call.
            method_name: Name of the method.
            *args: Arguments to pass to the method.

        Returns:
            The result of calling the method.
        """
        # Get the method from the class and bind it to self
        method = getattr(cls, method_name)
        # For unbound methods, we need to call with self
        return method(self, *args) if args else method(self)

    def _collect_from_chain(self, method_name, combine_func=None):
        """
        Collects results from a method across the inheritance chain.

        Args:
            method_name: Name of the method to call on each class.
            combine_func: Optional function to combine results. If None,
                         returns list of results.

        Returns:
            Combined results or list of results from each class in chain.
        """
        results = []
        chain = self._get_layout_chain()

        for layout_class in chain:
            # Check if this class defines its own version of the method
            if self._class_defines_method(layout_class, method_name):
                result = self._call_method_on_class(layout_class, method_name)
                if result:
                    results.append(result)

        if combine_func:
            return combine_func(results)
        return results

    def _collect_styles(self):
        """
        Collects all styles from the inheritance chain.

        Returns:
            str: Combined CSS from all layouts in the chain.
        """
        return self._collect_from_chain('styles', lambda r: '\n'.join(r))

    def _collect_scripts(self):
        """
        Collects all scripts from the inheritance chain.

        Returns:
            str: Combined JavaScript from all layouts in the chain.
        """
        return self._collect_from_chain('scripts', lambda r: '\n'.join(r))

    def _collect_body_attrs(self):
        """
        Collects and merges body attributes from all layouts in the chain.
        Child attributes override parent attributes with the same key.

        Returns:
            dict: Merged body attributes.
        """
        collected_attrs = {}
        chain = self._get_layout_chain()

        for layout_class in chain:
            if self._class_defines_method(layout_class, 'body_attrs'):
                class_attrs = self._call_method_on_class(layout_class, 'body_attrs')
                if class_attrs:
                    collected_attrs.update(class_attrs)

        return collected_attrs

    def _resolve_section(self, section_name):
        """
        Resolves a section by walking the inheritance chain from child to parent.
        Returns the first non-None result.

        Args:
            section_name: Name of the section method (e.g., 'header', 'footer')

        Returns:
            The result from the most specific class that returns a value, or None.
        """
        chain = self._get_layout_chain()

        # Walk from child to parent, return first non-None result
        for layout_class in reversed(chain):
            if self._class_defines_method(layout_class, section_name):
                result = self._call_method_on_class(layout_class, section_name)
                if result is not None:
                    return result

        return None

    # -------------------------------------------------------------------------
    # Overridable sections
    # -------------------------------------------------------------------------

    def head_content(self):
        """
        Override to add custom content to the <head> section.

        Returns a list of Node elements or a single Node.
        Default includes charset meta, viewport meta, title, and description.

        The viewport can be customized via the 'viewport' prop:
            Layout(..., viewport="width=device-width, initial-scale=1.0, maximum-scale=1.0")

        Set viewport to None or empty string to disable:
            Layout(..., viewport=None)

        Returns:
            list: List of Node elements for the head section.
        """
        elements = [meta(charset=self._meta_charset)]

        if self._viewport:
            elements.append(meta(name="viewport", content=self._viewport))

        if self._title:
            elements.append(title(self._title))
        if self._meta_description:
            elements.append(meta(name="description", content=self._meta_description))
        return elements

    def styles(self):
        """
        Override to define CSS styles for this layout.

        Styles from parent layouts are automatically included before this
        layout's styles. You only need to define styles specific to this layout.

        Returns:
            str: CSS string (without <style> tags).
        """
        return ""

    def scripts(self):
        """
        Override to define JavaScript for this layout.

        Scripts from parent layouts are automatically included before this
        layout's scripts. You only need to define scripts specific to this layout.

        Returns:
            str: JavaScript string (without <script> tags).
        """
        return ""

    def header(self):
        """
        Override to define the page header/navigation.

        If not overridden, the parent layout's header will be used.

        Returns:
            Node: A Node element for the header, or None.
        """
        return None

    def footer(self):
        """
        Override to define the page footer.

        If not overridden, the parent layout's footer will be used.

        Returns:
            Node: A Node element for the footer, or None.
        """
        return None

    def body_attrs(self):
        """
        Override to add attributes to the <body> element.

        Attributes from parent layouts are merged with this layout's attributes.
        Child attributes override parent attributes with the same key.

        Returns:
            dict: Dictionary of body attributes.
        """
        return {}

    def body_wrapper(self, content):
        """
        Override to wrap the main content in a custom container.

        By default, wraps content in a <main> element.

        Args:
            content: List of child Node elements to wrap.

        Returns:
            Node: A Node element containing the wrapped content.
        """
        return main(*content)

    # -------------------------------------------------------------------------
    # Lifecycle hooks
    # -------------------------------------------------------------------------

    def before_render(self):
        """
        Lifecycle hook called before the layout is rendered.

        Override to perform setup, modify props, or prepare state.
        For nested layouts, hooks are called in order from root parent to child.
        """
        self._lifecycle_state['before_render_called'] = True

    def after_render(self, node):
        """
        Lifecycle hook called after the layout is rendered.

        Override to perform cleanup or post-processing.
        For nested layouts, hooks are called in order from child to root parent.

        Args:
            node: The rendered Syqlorix document node.
        """
        self._lifecycle_state['after_render_called'] = True

    def _call_lifecycle_hooks(self, hook_name, *args):
        """
        Calls a lifecycle hook on all layouts in the inheritance chain.

        Args:
            hook_name: Name of the hook ('before_render' or 'after_render')
            *args: Arguments to pass to the hook
        """
        chain = self._get_layout_chain()

        # before_render: parent -> child
        # after_render: child -> parent
        if hook_name == 'after_render':
            chain = list(reversed(chain))

        for layout_class in chain:
            if self._class_defines_method(layout_class, hook_name):
                self._call_method_on_class(layout_class, hook_name, *args)

    # -------------------------------------------------------------------------
    # Rendering
    # -------------------------------------------------------------------------

    def render(self, indent=0, pretty=True):
        """
        Renders the layout to HTML.

        Calls lifecycle hooks in the correct order:
        1. before_render (parent -> child)
        2. create
        3. after_render (child -> parent)

        Args:
            indent: Indentation level for pretty printing.
            pretty: Whether to format output with indentation.

        Returns:
            str: Rendered HTML string.
        """
        # Call before_render chain (parent -> child)
        self._call_lifecycle_hooks('before_render')

        # Create the document
        self._lifecycle_state['create_called'] = True
        node = self.create(children=self.children)

        # Call after_render chain (child -> parent)
        self._call_lifecycle_hooks('after_render', node)

        if isinstance(node, Node):
            if not hasattr(node, 'scope_attr'):
                node.attributes[self.scope_attr] = ""
            return node.render(indent, pretty)
        elif node is not None:
            return str(node)
        return ""

    def create(self, children=None):
        """
        Creates the full page structure.

        Builds a complete HTML document with:
        - Head section (meta, title, styles)
        - Body section (header, content, footer, scripts)

        Args:
            children: Child elements to render in the content slot.

        Returns:
            Syqlorix: Complete HTML document node.
        """
        children = children or []

        # Build head section
        head_elements = []

        # Add head_content (meta, title, etc.)
        head_content_result = self.head_content()
        if head_content_result:
            if isinstance(head_content_result, (list, tuple)):
                head_elements.extend(head_content_result)
            else:
                head_elements.append(head_content_result)

        # Add collected styles from inheritance chain
        all_styles = self._collect_styles()
        if all_styles:
            head_elements.append(style(all_styles))

        # Build body section
        body_elements = []

        # Add header (resolved from inheritance chain)
        header_content = self._resolve_section('header')
        if header_content:
            body_elements.append(header_content)

        # Add main content slot (wrapped)
        wrapped_content = self.body_wrapper(children)
        if wrapped_content:
            body_elements.append(wrapped_content)

        # Add footer (resolved from inheritance chain)
        footer_content = self._resolve_section('footer')
        if footer_content:
            body_elements.append(footer_content)

        # Add collected scripts from inheritance chain
        all_scripts = self._collect_scripts()
        if all_scripts:
            body_elements.append(script(all_scripts))

        # Build the full Syqlorix document with merged body attributes
        body_attributes = self._collect_body_attrs()

        return Syqlorix(
            head(*head_elements),
            body(*body_elements, **body_attributes),
            lang=self._lang
        )
