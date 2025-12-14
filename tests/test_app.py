"""
Tests for Syqlorix application routing and request handling.
"""

import pytest
from syqlorix import Syqlorix, body, h1, p, div, a, form, input_, head, style, script
from syqlorix.core import Request, Blueprint, redirect


# =============================================================================
# Basic Application Tests
# =============================================================================

class TestBasicRouting:
    """Tests for basic route handling."""

    def test_home_page(self):
        """Test a simple home page route."""
        app = Syqlorix()

        @app.route('/')
        def home(request):
            return h1("Welcome!")

        client = app.test_client()
        response = client.get('/')

        assert response.status_code == 200
        assert "Welcome!" in response.text

    def test_multiple_routes(self):
        """Test multiple routes in the same app."""
        app = Syqlorix()

        @app.route('/')
        def home(request):
            return h1("Home")

        @app.route('/about')
        def about(request):
            return h1("About")

        @app.route('/contact')
        def contact(request):
            return h1("Contact")

        client = app.test_client()

        assert "Home" in client.get('/').text
        assert "About" in client.get('/about').text
        assert "Contact" in client.get('/contact').text

    def test_404_for_unknown_route(self):
        """Test that unknown routes return 404."""
        app = Syqlorix()

        @app.route('/')
        def home(request):
            return h1("Home")

        client = app.test_client()
        response = client.get('/nonexistent')

        assert response.status_code == 404

    def test_route_with_path_parameter(self):
        """Test routes with dynamic path parameters."""
        app = Syqlorix()

        @app.route('/user/<username>')
        def user_profile(request):
            return h1(f"User: {request.path_params['username']}")

        client = app.test_client()
        response = client.get('/user/john')

        assert response.status_code == 200
        assert "User: john" in response.text

    def test_route_with_multiple_path_parameters(self):
        """Test routes with multiple path parameters."""
        app = Syqlorix()

        @app.route('/user/<username>/post/<post_id>')
        def user_post(request):
            username = request.path_params['username']
            post_id = request.path_params['post_id']
            return div(h1(f"{username}'s Post"), p(f"Post ID: {post_id}"))

        client = app.test_client()
        response = client.get('/user/alice/post/123')

        assert response.status_code == 200
        assert "alice" in response.text
        assert "123" in response.text


class TestHTTPMethods:
    """Tests for different HTTP methods."""

    def test_get_request(self):
        """Test GET request handling."""
        app = Syqlorix()

        @app.route('/api/data', methods=['GET'])
        def get_data(request):
            return div("GET response")

        client = app.test_client()
        response = client.get('/api/data')

        assert response.status_code == 200
        assert "GET response" in response.text

    def test_post_request(self):
        """Test POST request handling."""
        app = Syqlorix()

        @app.route('/api/submit', methods=['POST'])
        def submit_data(request):
            return div("POST received")

        client = app.test_client()
        response = client.post('/api/submit')

        assert response.status_code == 200
        assert "POST received" in response.text

    def test_method_not_allowed(self):
        """Test that wrong method returns 405."""
        app = Syqlorix()

        @app.route('/api/data', methods=['GET'])
        def get_only(request):
            return div("GET only")

        client = app.test_client()
        response = client.post('/api/data')

        assert response.status_code == 405

    def test_multiple_methods(self):
        """Test route accepting multiple methods."""
        app = Syqlorix()

        @app.route('/api/resource', methods=['GET', 'POST'])
        def resource(request):
            return div(f"Method: {request.method}")

        client = app.test_client()

        get_response = client.get('/api/resource')
        assert "Method: GET" in get_response.text

        post_response = client.post('/api/resource')
        assert "Method: POST" in post_response.text


class TestRedirects:
    """Tests for redirect functionality."""

    def test_redirect(self):
        """Test redirect response."""
        app = Syqlorix()

        @app.route('/old')
        def old_page(request):
            return redirect('/new')

        @app.route('/new')
        def new_page(request):
            return h1("New Page")

        client = app.test_client()
        response = client.get('/old')

        assert response.status_code == 302
        assert response.headers.get('Location') == '/new'

    def test_redirect_with_custom_status(self):
        """Test redirect with custom status code."""
        app = Syqlorix()

        @app.route('/moved')
        def moved_permanently(request):
            return redirect('/destination', status_code=301)

        client = app.test_client()
        response = client.get('/moved')

        assert response.status_code == 301


class TestBlueprint:
    """Tests for Blueprint functionality."""

    def test_blueprint_creation(self):
        """Test that blueprints can be created."""
        api = Blueprint('api', url_prefix='/api')
        assert api is not None
        assert api.name == 'api'
        assert api.url_prefix == '/api'

    def test_blueprint_route_registration(self):
        """Test that routes can be registered on blueprints."""
        api = Blueprint('api', url_prefix='/api')

        @api.route('/users')
        def get_users(request):
            return div("Users list")

        # Verify the route was registered on the blueprint
        assert len(api._routes) > 0


class TestComplexResponses:
    """Tests for complex response types."""

    def test_full_document_response(self):
        """Test returning a full Syqlorix document."""
        app = Syqlorix()

        @app.route('/')
        def home(request):
            return Syqlorix(
                head(style("body { color: blue; }")),
                body(h1("Full Document"))
            )

        client = app.test_client()
        response = client.get('/')

        assert response.status_code == 200
        assert "<!DOCTYPE html>" in response.text
        assert "color: blue" in response.text
        assert "Full Document" in response.text

    def test_nested_elements(self):
        """Test deeply nested element structure."""
        app = Syqlorix()

        @app.route('/')
        def home(request):
            return div(
                div(
                    div(
                        div(
                            p("Deep content"),
                            class_="level-4"
                        ),
                        class_="level-3"
                    ),
                    class_="level-2"
                ),
                class_="level-1"
            )

        client = app.test_client()
        response = client.get('/')

        assert response.status_code == 200
        assert "Deep content" in response.text
        assert "level-1" in response.text
        assert "level-4" in response.text


class TestRequest:
    """Tests for Request object."""

    def test_request_method(self):
        """Test request method attribute."""
        app = Syqlorix()

        @app.route('/echo', methods=['GET', 'POST'])
        def echo(request):
            return div(f"Method: {request.method}")

        client = app.test_client()

        get_response = client.get('/echo')
        assert "Method: GET" in get_response.text

        post_response = client.post('/echo')
        assert "Method: POST" in post_response.text

    def test_request_path(self):
        """Test request path attribute."""
        app = Syqlorix()

        @app.route('/test/path')
        def test_path(request):
            return div(f"Path: {request.path}")

        client = app.test_client()
        response = client.get('/test/path')

        assert "Path: /test/path" in response.text

    def test_request_path_params(self):
        """Test request path_params attribute."""
        app = Syqlorix()

        @app.route('/item/<item_id>/detail/<detail_id>')
        def item_detail(request):
            item_id = request.path_params.get('item_id')
            detail_id = request.path_params.get('detail_id')
            return div(f"Item: {item_id}, Detail: {detail_id}")

        client = app.test_client()
        response = client.get('/item/42/detail/7')

        assert "Item: 42" in response.text
        assert "Detail: 7" in response.text


class TestStaticGeneration:
    """Tests for static site generation capabilities."""

    def test_route_renders_html(self):
        """Test that routes render valid HTML."""
        app = Syqlorix()

        @app.route('/')
        def home(request):
            return Syqlorix(
                head(),
                body(h1("Static Page"))
            )

        client = app.test_client()
        response = client.get('/')

        assert response.status_code == 200
        assert "<html" in response.text
        assert "</html>" in response.text
        assert "Static Page" in response.text
