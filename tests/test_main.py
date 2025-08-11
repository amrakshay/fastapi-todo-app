import os
from fastapi.testclient import TestClient
from unittest.mock import patch, Mock

# Changing working directory to the root of the project, so it can find configurations
current_file_dir = os.path.dirname(__file__)
working_dir = os.path.join(current_file_dir, '../')
os.chdir(working_dir)

# Set up test environment
os.environ["CONFIG_PATH"] = "conf"
os.environ["EXT_CONFIG_PATH"] = "tests/test_conf"

# Import the app
from main import app

client = TestClient(app)


# Helper to mock RBAC permission check
def mock_permission_check(status_code, content):
    return Mock(status_code=status_code, content=content)


class TestApplicationMiddleware:
    """Test suite for application middleware and basic functionality"""

    @classmethod
    def teardown_class(cls):
        """Clean up test files after all tests are executed."""
        try:
            os.remove('tests/test.db')
        except:
            pass

    def test_healthcheck_endpoint(self):
        """Test the healthcheck endpoint"""
        response = client.get("/")
        assert response.status_code == 200
        assert "ToDo Portal Running" in response.text

        response = client.get("/api/healthcheck/status")
        assert response.status_code == 200
        assert "ToDo Portal Running" in response.text

    @patch("main.check_user_role_permission")
    def test_missing_tenant_id_header(self, mock_check_user_role_permission):
        """Test that requests without tenant ID header are rejected"""
        # The middleware should catch this before RBAC
        response = client.get("/api/todos")
        
        assert response.status_code == 400
        data = response.json()
        assert "Missing 'x-tenant-id' header" in data["message"]

    @patch("main.check_user_role_permission")
    def test_rbac_permission_denied(self, mock_check_user_role_permission):
        """Test RBAC permission denied"""
        mock_check_user_role_permission.return_value = mock_permission_check(403, "Permission denied")
        
        headers = {"x-tenant-id": "test-tenant"}
        response = client.get("/api/todos", headers=headers)
        
        assert response.status_code == 403
        data = response.json()
        assert data["error"] == "Unauthorized"

    @patch("main.check_user_role_permission")
    def test_rbac_bad_request(self, mock_check_user_role_permission):
        """Test RBAC bad request"""
        mock_check_user_role_permission.return_value = mock_permission_check(400, "Bad request")
        
        headers = {"x-tenant-id": "test-tenant"}
        response = client.get("/api/todos", headers=headers)
        
        assert response.status_code == 400
        data = response.json()
        assert data["error"] == "Bad Request"

    @patch("main.check_user_role_permission")
    def test_rbac_internal_server_error(self, mock_check_user_role_permission):
        """Test RBAC internal server error"""
        mock_check_user_role_permission.return_value = mock_permission_check(500, "Internal error")
        
        headers = {"x-tenant-id": "test-tenant"}
        response = client.get("/api/todos", headers=headers)
        
        assert response.status_code == 500
        data = response.json()
        assert data["error"] == "Internal Server Error"

    @patch("main.check_user_role_permission")
    def test_successful_request_with_valid_headers(self, mock_check_user_role_permission):
        """Test successful request with valid headers"""
        mock_check_user_role_permission.return_value = mock_permission_check(200, "OK")
        
        headers = {
            "x-tenant-id": "test-tenant",
            "x-user-role": "USER",
            "email": "test@example.com"
        }
        
        response = client.get("/api/todos", headers=headers)
        
        # Should reach the endpoint (might get 404 or other response based on todo logic)
        # The important thing is that it's not rejected by middleware
        assert response.status_code != 400  # Not a middleware rejection

    @patch("main.check_user_role_permission")
    def test_api_validation_error(self, mock_check_user_role_permission):
        """Test FastAPI validation error handling"""
        mock_check_user_role_permission.return_value = mock_permission_check(200, "OK")
        
        headers = {"x-tenant-id": "test-tenant"}
        
        # Send invalid JSON data
        response = client.post("/api/todos", json={"invalid": "data"}, headers=headers)
        
        # Should get validation error (FastAPI returns 422 for validation errors)
        assert response.status_code == 422
        data = response.json()
        assert "detail" in data  # FastAPI validation errors have "detail" field

    def test_path_not_found(self):
        """Test 404 path not found handling"""
        response = client.get("/nonexistent/path")
        
        assert response.status_code == 404
        data = response.json()
        assert data["error_code"] == 404
        assert data["success"] is False
        assert "Path Not Found" in data["message"]

    @patch("main.check_user_role_permission")
    def test_request_with_different_tenants(self, mock_check_user_role_permission):
        """Test that requests with different tenant IDs are processed separately"""
        mock_check_user_role_permission.return_value = mock_permission_check(200, "OK")
        
        # Request with tenant 1
        headers1 = {"x-tenant-id": "tenant-1"}
        response1 = client.get("/api/todos", headers=headers1)
        
        # Request with tenant 2  
        headers2 = {"x-tenant-id": "tenant-2"}
        response2 = client.get("/api/todos", headers=headers2)
        
        # Both should be processed (not rejected by middleware)
        assert response1.status_code != 400
        assert response2.status_code != 400

    def test_cors_and_options_request(self):
        """Test CORS handling if needed"""
        headers = {"x-tenant-id": "test-tenant"}
        response = client.options("/api/todos", headers=headers)
        # Should not be rejected by middleware (though endpoint might not exist)
        assert response.status_code != 400  # Not a middleware rejection