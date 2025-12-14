"""
Demo: Template Inheritance with Layouts

This demo shows how to use the Layout class to create reusable page structures
with template inheritance. Layouts define a base page structure with overridable
sections (styles, header, footer) and a slot where child content is rendered.

Features demonstrated:
- Basic Layout usage
- Nested layout inheritance (parent attribute)
- Automatic style/script inheritance
- Lifecycle hooks (before_render, after_render)
- Custom body wrappers
- Section overrides (header, footer)
- Three-level inheritance chain
"""

from syqlorix import (
    Layout, Syqlorix, div, h1, h2, h3, h4, p, a, nav, ul, li, small,
    section, article, span, footer as footer_tag, header as header_tag,
    form, input_, button, meta, link, time
)

# =============================================================================
# Level 1: Base Layout - Root of the inheritance chain
# =============================================================================

class BaseLayout(Layout):
    """
    Root layout providing site-wide styling and structure.
    All other layouts inherit from this one.

    Demonstrates:
    - Basic styles() override
    - header() and footer() sections
    - Default body wrapper (main element)
    """

    def styles(self):
        return """
            /* === CSS Reset & Base Styles === */
            *, *::before, *::after {
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }

            body {
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
                line-height: 1.6;
                color: #333;
                background: #f8fafc;
                min-height: 100vh;
                display: flex;
                flex-direction: column;
            }

            /* === Site Header === */
            .site-header {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                padding: 1rem 2rem;
                box-shadow: 0 2px 10px rgba(0,0,0,0.1);
                position: sticky;
                top: 0;
                z-index: 100;
            }

            .site-header nav {
                display: flex;
                justify-content: space-between;
                align-items: center;
                max-width: 1200px;
                margin: 0 auto;
            }

            .site-header .logo {
                font-size: 1.5rem;
                font-weight: bold;
                text-decoration: none;
                color: white;
            }

            .site-header ul {
                list-style: none;
                display: flex;
                gap: 2rem;
            }

            .site-header a {
                color: white;
                text-decoration: none;
                transition: opacity 0.2s;
            }

            .site-header a:hover {
                opacity: 0.8;
            }

            /* === Main Content Area === */
            main {
                flex: 1;
                max-width: 1200px;
                width: 100%;
                margin: 2rem auto;
                padding: 0 2rem;
            }

            /* === Site Footer === */
            .site-footer {
                background: #1a202c;
                color: #a0aec0;
                padding: 2rem;
                text-align: center;
                margin-top: auto;
            }

            .site-footer a {
                color: #90cdf4;
                text-decoration: none;
            }

            .site-footer a:hover {
                text-decoration: underline;
            }

            /* === Utility Classes === */
            .card {
                background: white;
                border-radius: 8px;
                box-shadow: 0 2px 10px rgba(0,0,0,0.05);
                padding: 2rem;
            }

            .text-muted {
                color: #718096;
            }
        """

    def scripts(self):
        return """
            // Base layout scripts - available to all pages
            console.log('Syqlorix Layout Demo loaded');

            // Simple utility for highlighting active nav item
            document.addEventListener('DOMContentLoaded', function() {
                const currentPath = window.location.pathname;
                const navLinks = document.querySelectorAll('.site-header a');
                navLinks.forEach(link => {
                    if (link.getAttribute('href') === currentPath) {
                        link.style.fontWeight = 'bold';
                        link.style.textDecoration = 'underline';
                    }
                });
            });
        """

    def header(self):
        return header_tag(
            nav(
                a("Syqlorix", href="/", class_="logo"),
                ul(
                    li(a("Home", href="/")),
                    li(a("Blog", href="/blog")),
                    li(a("Docs", href="/docs")),
                    li(a("About", href="/about")),
                    li(a("Contact", href="/contact"))
                )
            ),
            class_="site-header"
        )

    def footer(self):
        return footer_tag(
            p("Built with ",
              a("Syqlorix", href="https://github.com/Syqlorix/Syqlorix"),
              " - The hyper-minimalist Python web framework"),
            small("Template inheritance demo | ",
                  a("View Source", href="https://github.com/Syqlorix/Syqlorix/blob/main/demo-layout.py")),
            class_="site-footer"
        )


# =============================================================================
# Level 2: Blog Layout - Inherits from BaseLayout
# =============================================================================

class BlogLayout(BaseLayout):
    """
    Layout for blog pages with a two-column layout (content + sidebar).

    Demonstrates:
    - Nested inheritance with `parent = BaseLayout`
    - Styles are automatically combined (parent + child)
    - Custom body_wrapper() to add sidebar
    - Inherits header/footer from parent
    """

    # Enable nested layout inheritance
    parent = BaseLayout

    def styles(self):
        # Note: Parent styles are automatically included!
        # We only need to define blog-specific styles here.
        return """
            /* === Blog Layout Styles === */
            .blog-container {
                display: grid;
                grid-template-columns: 1fr 300px;
                gap: 2rem;
            }

            @media (max-width: 768px) {
                .blog-container {
                    grid-template-columns: 1fr;
                }
            }

            .blog-post {
                background: white;
                padding: 2rem;
                border-radius: 8px;
                box-shadow: 0 2px 10px rgba(0,0,0,0.05);
                margin-bottom: 2rem;
            }

            .blog-post h2 {
                color: #667eea;
                margin-bottom: 0.5rem;
            }

            .blog-post .meta {
                color: #718096;
                font-size: 0.875rem;
                margin-bottom: 1rem;
            }

            .blog-post .excerpt {
                color: #4a5568;
            }

            .sidebar {
                position: sticky;
                top: 100px;
                height: fit-content;
            }

            .sidebar-section {
                background: white;
                padding: 1.5rem;
                border-radius: 8px;
                box-shadow: 0 2px 10px rgba(0,0,0,0.05);
                margin-bottom: 1.5rem;
            }

            .sidebar-section h3 {
                color: #2d3748;
                margin-bottom: 1rem;
                padding-bottom: 0.5rem;
                border-bottom: 2px solid #667eea;
                font-size: 1rem;
            }

            .sidebar-section ul {
                list-style: none;
            }

            .sidebar-section li {
                padding: 0.5rem 0;
                border-bottom: 1px solid #edf2f7;
            }

            .sidebar-section li:last-child {
                border-bottom: none;
            }

            .sidebar-section a {
                color: #667eea;
                text-decoration: none;
            }

            .sidebar-section a:hover {
                text-decoration: underline;
            }

            .tag {
                display: inline-block;
                background: #edf2f7;
                color: #4a5568;
                padding: 0.25rem 0.5rem;
                border-radius: 4px;
                font-size: 0.75rem;
                margin-right: 0.5rem;
                margin-bottom: 0.5rem;
            }
        """

    def scripts(self):
        # Child scripts are also combined with parent scripts
        return """
            // Blog-specific scripts
            console.log('Blog layout loaded');
        """

    def body_wrapper(self, content):
        """Override to create two-column blog layout with sidebar."""
        return div(
            div(*content, class_="blog-content"),
            div(
                div(
                    h3("Categories"),
                    ul(
                        li(a("Python", href="/category/python")),
                        li(a("Web Development", href="/category/web")),
                        li(a("Tutorials", href="/category/tutorials")),
                        li(a("Framework Updates", href="/category/updates"))
                    ),
                    class_="sidebar-section"
                ),
                div(
                    h3("Popular Tags"),
                    div(
                        span("python", class_="tag"),
                        span("web", class_="tag"),
                        span("html", class_="tag"),
                        span("css", class_="tag"),
                        span("components", class_="tag"),
                        span("layouts", class_="tag")
                    ),
                    class_="sidebar-section"
                ),
                class_="sidebar"
            ),
            class_="blog-container"
        )


# =============================================================================
# Level 3: Featured Blog Layout - Inherits from BlogLayout
# =============================================================================

class FeaturedBlogLayout(BlogLayout):
    """
    Layout for featured/highlighted blog posts with additional styling.

    Demonstrates:
    - Three-level inheritance chain: BaseLayout -> BlogLayout -> FeaturedBlogLayout
    - All styles from ancestors are automatically combined
    - Lifecycle hooks (before_render, after_render)
    - Custom props handling
    """

    # Second-level inheritance
    parent = BlogLayout

    def __init__(self, *children, **props):
        super().__init__(*children, **props)
        self._featured_label = props.get('featured_label', 'Featured Post')
        self._render_count = 0

    def before_render(self):
        """Called before rendering - good for setup/validation."""
        super().before_render()
        self._render_count += 1
        print(f"[Lifecycle] FeaturedBlogLayout.before_render() - render #{self._render_count}")

    def after_render(self, node):
        """Called after rendering - good for cleanup/logging."""
        super().after_render(node)
        print(f"[Lifecycle] FeaturedBlogLayout.after_render() - completed")

    def styles(self):
        # Add featured-specific styles on top of BlogLayout styles
        return """
            /* === Featured Post Styles === */
            .featured-banner {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                padding: 0.5rem 1rem;
                border-radius: 8px 8px 0 0;
                font-size: 0.875rem;
                font-weight: bold;
                text-transform: uppercase;
                letter-spacing: 0.05em;
            }

            .featured-post {
                border: 2px solid #667eea;
                border-radius: 8px;
                overflow: hidden;
            }

            .featured-post .blog-post {
                border-radius: 0;
                margin-bottom: 0;
            }

            .featured-post h2 {
                font-size: 1.75rem;
            }
        """

    def body_wrapper(self, content):
        """Wrap featured posts with a special banner."""
        # Get the parent's body wrapper result
        blog_wrapper = super().body_wrapper(content)

        # Wrap the first blog post with featured styling
        return div(
            div(self._featured_label, class_="featured-banner"),
            blog_wrapper,
            class_="featured-post"
        )


# =============================================================================
# Landing Page Layout - Alternative branch from BaseLayout
# =============================================================================

class LandingLayout(BaseLayout):
    """
    Layout for landing/marketing pages with hero section.

    Demonstrates:
    - Alternative inheritance branch (not through BlogLayout)
    - Custom props for hero content
    - Override of body_wrapper for hero section
    """

    parent = BaseLayout

    def __init__(self, *children, **props):
        super().__init__(*children, **props)
        self._hero_title = props.get('hero_title', 'Welcome')
        self._hero_subtitle = props.get('hero_subtitle', '')
        self._hero_cta = props.get('hero_cta', None)
        self._hero_cta_link = props.get('hero_cta_link', '#')

    def styles(self):
        return """
            /* === Landing Page Styles === */
            .hero {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                padding: 6rem 2rem;
                text-align: center;
                margin: -2rem -2rem 2rem -2rem;
            }

            .hero h1 {
                font-size: 3rem;
                margin-bottom: 1rem;
                font-weight: 800;
            }

            .hero p {
                font-size: 1.25rem;
                opacity: 0.9;
                max-width: 600px;
                margin: 0 auto 2rem;
            }

            .hero-cta {
                display: inline-block;
                background: white;
                color: #667eea;
                padding: 1rem 2rem;
                border-radius: 8px;
                text-decoration: none;
                font-weight: bold;
                transition: transform 0.2s, box-shadow 0.2s;
            }

            .hero-cta:hover {
                transform: translateY(-2px);
                box-shadow: 0 4px 20px rgba(0,0,0,0.2);
            }

            .features {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
                gap: 2rem;
                margin: 3rem 0;
            }

            .feature-card {
                background: white;
                padding: 2rem;
                border-radius: 8px;
                box-shadow: 0 2px 10px rgba(0,0,0,0.05);
                text-align: center;
                transition: transform 0.2s;
            }

            .feature-card:hover {
                transform: translateY(-4px);
            }

            .feature-card h3 {
                color: #667eea;
                margin-bottom: 1rem;
            }

            .feature-card p {
                color: #4a5568;
            }
        """

    def body_wrapper(self, content):
        """Add hero section before main content."""
        hero_elements = [h1(self._hero_title)]

        if self._hero_subtitle:
            hero_elements.append(p(self._hero_subtitle))

        if self._hero_cta:
            hero_elements.append(a(self._hero_cta, href=self._hero_cta_link, class_="hero-cta"))

        return div(
            section(*hero_elements, class_="hero"),
            div(*content, style="max-width: 1200px; margin: 0 auto;")
        )


# =============================================================================
# Documentation Layout - Another branch with specialized structure
# =============================================================================

class DocsLayout(BaseLayout):
    """
    Layout for documentation pages with navigation sidebar.

    Demonstrates:
    - Different sidebar pattern than BlogLayout
    - Custom header override (adds doc version)
    """

    parent = BaseLayout

    def __init__(self, *children, **props):
        super().__init__(*children, **props)
        self._doc_version = props.get('doc_version', '1.0')
        self._current_section = props.get('current_section', '')

    def styles(self):
        return """
            /* === Documentation Layout Styles === */
            .docs-container {
                display: grid;
                grid-template-columns: 250px 1fr;
                gap: 2rem;
            }

            @media (max-width: 768px) {
                .docs-container {
                    grid-template-columns: 1fr;
                }
            }

            .docs-nav {
                background: white;
                padding: 1.5rem;
                border-radius: 8px;
                box-shadow: 0 2px 10px rgba(0,0,0,0.05);
                position: sticky;
                top: 100px;
                height: fit-content;
            }

            .docs-nav h4 {
                color: #2d3748;
                margin-bottom: 1rem;
                font-size: 0.875rem;
                text-transform: uppercase;
                letter-spacing: 0.05em;
            }

            .docs-nav ul {
                list-style: none;
            }

            .docs-nav li {
                margin-bottom: 0.5rem;
            }

            .docs-nav a {
                color: #4a5568;
                text-decoration: none;
                display: block;
                padding: 0.5rem;
                border-radius: 4px;
                transition: background 0.2s;
            }

            .docs-nav a:hover,
            .docs-nav a.active {
                background: #edf2f7;
                color: #667eea;
            }

            .docs-content {
                background: white;
                padding: 2rem;
                border-radius: 8px;
                box-shadow: 0 2px 10px rgba(0,0,0,0.05);
            }

            .docs-content h1 {
                color: #2d3748;
                margin-bottom: 1rem;
                padding-bottom: 1rem;
                border-bottom: 2px solid #edf2f7;
            }

            .docs-content h2 {
                color: #4a5568;
                margin: 2rem 0 1rem;
            }

            .docs-content code {
                background: #edf2f7;
                padding: 0.25rem 0.5rem;
                border-radius: 4px;
                font-family: 'Monaco', 'Menlo', monospace;
            }

            .version-badge {
                background: #48bb78;
                color: white;
                padding: 0.25rem 0.5rem;
                border-radius: 4px;
                font-size: 0.75rem;
                margin-left: 0.5rem;
            }
        """

    def header(self):
        """Override header to add documentation version badge."""
        return header_tag(
            nav(
                div(
                    a("Syqlorix", href="/", class_="logo"),
                    span(f"v{self._doc_version}", class_="version-badge")
                ),
                ul(
                    li(a("Home", href="/")),
                    li(a("Blog", href="/blog")),
                    li(a("Docs", href="/docs")),
                    li(a("About", href="/about"))
                )
            ),
            class_="site-header"
        )

    def body_wrapper(self, content):
        """Create docs layout with navigation sidebar."""
        return div(
            nav(
                h4("Documentation"),
                ul(
                    li(a("Getting Started", href="/docs",
                         class_="active" if self._current_section == "getting-started" else "")),
                    li(a("Components", href="/docs/components",
                         class_="active" if self._current_section == "components" else "")),
                    li(a("Layouts", href="/docs/layouts",
                         class_="active" if self._current_section == "layouts" else "")),
                    li(a("Routing", href="/docs/routing",
                         class_="active" if self._current_section == "routing" else "")),
                    li(a("State Management", href="/docs/state",
                         class_="active" if self._current_section == "state" else "")),
                    li(a("API Reference", href="/docs/api",
                         class_="active" if self._current_section == "api" else ""))
                ),
                class_="docs-nav"
            ),
            div(*content, class_="docs-content"),
            class_="docs-container"
        )


# =============================================================================
# Application Routes
# =============================================================================

doc = Syqlorix()


@doc.route('/')
def home(request):
    """Landing page demonstrating LandingLayout."""
    return LandingLayout(
        div(
            div(
                h3("Pure Python"),
                p("Write entire web pages using only Python. No templates needed."),
                class_="feature-card"
            ),
            div(
                h3("Template Inheritance"),
                p("Create nested layouts with automatic style and script inheritance."),
                class_="feature-card"
            ),
            div(
                h3("Lifecycle Hooks"),
                p("Use before_render and after_render for setup and cleanup."),
                class_="feature-card"
            ),
            class_="features"
        ),
        title="Syqlorix - Python Web Framework",
        hero_title="Build Web Pages in Pure Python",
        hero_subtitle="A hyper-minimalist framework with powerful template inheritance.",
        hero_cta="Get Started",
        hero_cta_link="/docs"
    )


@doc.route('/blog')
def blog(request):
    """Blog listing page using BlogLayout."""
    return BlogLayout(
        article(
            h2("Understanding Template Inheritance"),
            p("December 5, 2024", class_="meta"),
            p("The Layout class provides a powerful way to create reusable page structures "
              "with nested inheritance, automatic style combining, and lifecycle hooks.",
              class_="excerpt"),
            class_="blog-post"
        ),
        article(
            h2("Getting Started with Syqlorix"),
            p("December 4, 2024", class_="meta"),
            p("Learn how to build your first web page with Syqlorix. We'll cover "
              "basic components, routing, and layout creation.", class_="excerpt"),
            class_="blog-post"
        ),
        article(
            h2("Component Lifecycle Methods"),
            p("December 3, 2024", class_="meta"),
            p("Deep dive into before_render, after_render, and how they work "
              "with nested layout inheritance.", class_="excerpt"),
            class_="blog-post"
        ),
        title="Blog - Syqlorix"
    )


@doc.route('/blog/featured')
def featured_blog(request):
    """Featured blog post using three-level inheritance."""
    return FeaturedBlogLayout(
        article(
            h2("Announcing Layout Inheritance in Syqlorix"),
            p("December 5, 2024 by the Syqlorix Team", class_="meta"),
            p("We're excited to announce the new Layout class with full support for "
              "nested inheritance, automatic style/script combining, and lifecycle hooks. "
              "This feature brings Django-style template inheritance to pure Python.",
              class_="excerpt"),
            p("Watch the console for lifecycle hook messages!", class_="text-muted"),
            class_="blog-post"
        ),
        title="Featured: Layout Inheritance - Syqlorix",
        featured_label="Editor's Pick"
    )


@doc.route('/docs')
def docs(request):
    """Documentation page using DocsLayout."""
    return DocsLayout(
        h1("Getting Started"),
        p("Welcome to Syqlorix! This guide will help you build your first web page."),
        h2("Installation"),
        p("Install Syqlorix using pip:"),
        p("pip install syqlorix", style="background: #2d3748; color: #e2e8f0; padding: 1rem; border-radius: 4px; font-family: monospace;"),
        h2("Your First Page"),
        p("Create a file called ", span("app.py", style="font-family: monospace;"), " with the following content:"),
        title="Documentation - Syqlorix",
        doc_version="1.2.8",
        current_section="getting-started"
    )


@doc.route('/docs/layouts')
def docs_layouts(request):
    """Documentation for the Layout system."""
    return DocsLayout(
        h1("Layout System"),
        p("Layouts provide a way to define reusable page structures with inheritance."),
        h2("Basic Usage"),
        p("Create a layout by extending the ", span("Layout", style="font-family: monospace;"), " class:"),
        h2("Nested Inheritance"),
        p("Use the ", span("parent", style="font-family: monospace;"),
          " class attribute to enable inheritance:"),
        h2("Lifecycle Hooks"),
        p("Layouts support ", span("before_render", style="font-family: monospace;"),
          " and ", span("after_render", style="font-family: monospace;"), " hooks."),
        title="Layouts - Syqlorix Documentation",
        doc_version="1.2.8",
        current_section="layouts"
    )


@doc.route('/about')
def about(request):
    """About page using base layout."""
    return BaseLayout(
        section(
            h1("About Syqlorix"),
            p("Syqlorix is a hyper-minimalist Python package for building full HTML documents "
              "from a single Python script."),
            h2("Template Inheritance"),
            p("This demo showcases the powerful Layout system with:"),
            ul(
                li("Nested layout inheritance (parent attribute)"),
                li("Automatic style and script combining"),
                li("Lifecycle hooks (before_render, after_render)"),
                li("Custom body wrappers"),
                li("Section overrides (header, footer)"),
                style="margin-left: 1.5rem; margin-top: 1rem;"
            ),
            class_="card"
        ),
        title="About - Syqlorix"
    )


@doc.route('/contact')
def contact(request):
    """Contact page using base layout."""
    return BaseLayout(
        section(
            h1("Contact Us"),
            p("We'd love to hear from you!"),
            div(
                h3("Community"),
                ul(
                    li(a("GitHub Repository", href="https://github.com/Syqlorix/Syqlorix")),
                    li(a("Discord Server", href="https://discord.gg/KN8qZh5c98")),
                    li(a("Issue Tracker", href="https://github.com/Syqlorix/Syqlorix/issues")),
                    style="margin-left: 1.5rem; margin-top: 0.5rem;"
                ),
                style="margin-top: 2rem;"
            ),
            class_="card"
        ),
        title="Contact - Syqlorix"
    )


# =============================================================================
# Main Entry Point
# =============================================================================

if __name__ == "__main__":
    print("""
╔══════════════════════════════════════════════════════════════════════════════╗
║                     Syqlorix Layout Inheritance Demo                        ║
╠══════════════════════════════════════════════════════════════════════════════╣
║                                                                              ║
║  This demo showcases the template inheritance system:                        ║
║                                                                              ║
║  Layout Hierarchy:                                                           ║
║  ┌─────────────────────────────────────────────────────────────────────┐    ║
║  │  Layout (base class)                                                 │    ║
║  │    └── BaseLayout (site-wide styles, header, footer)                │    ║
║  │          ├── BlogLayout (two-column with sidebar)                   │    ║
║  │          │     └── FeaturedBlogLayout (featured post styling)       │    ║
║  │          ├── LandingLayout (hero section)                           │    ║
║  │          └── DocsLayout (documentation navigation)                  │    ║
║  └─────────────────────────────────────────────────────────────────────┘    ║
║                                                                              ║
║  Routes:                                                                     ║
║    /              - Landing page (LandingLayout)                            ║
║    /blog          - Blog listing (BlogLayout)                               ║
║    /blog/featured - Featured post (FeaturedBlogLayout - 3 levels!)          ║
║    /docs          - Documentation (DocsLayout)                              ║
║    /docs/layouts  - Layout docs (DocsLayout)                                ║
║    /about         - About page (BaseLayout)                                 ║
║    /contact       - Contact page (BaseLayout)                               ║
║                                                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝

Run with: syqlorix run demo-layout.py
    """)
