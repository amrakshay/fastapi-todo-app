import os
from unittest import TestCase
from unittest.mock import patch, MagicMock

# Changing working directory to the root of the project, so it can find configurations
current_file_dir = os.path.dirname(__file__)
working_dir = os.path.join(current_file_dir, '../')
os.chdir(working_dir)

# Set up test environment
os.environ["CONFIG_PATH"] = "conf"
os.environ["EXT_CONFIG_PATH"] = "tests/test_conf"

from server import main


class TestMainFunction(TestCase):
    """Test suite for the server.py main function"""

    @classmethod
    def teardown_class(cls):
        """Clean up test files after all tests are executed."""
        try:
            os.remove('tests/test.db')
        except:
            pass

    @patch("uvicorn.run")
    def test_main_function_calls_uvicorn_correctly(self, mock_uvicorn_run):
        """Test that main function calls uvicorn with correct parameters"""
        
        def mock_get_property_value_int(key, default):
            if key == "server.port":
                return 8000
            elif key == "server.uvicorn.workers":
                return 1
            return default
        
        # Mock config_utils to return specific values
        with patch("privacera_shield_common.config_utils.get_property_value", return_value="0.0.0.0"), \
             patch("privacera_shield_common.config_utils.get_property_value_int", side_effect=mock_get_property_value_int):
            
            # Call the main function
            main()
            
            # Verify uvicorn was called with correct parameters
            mock_uvicorn_run.assert_called_once_with(
                app="main:app",
                host="0.0.0.0",
                port=8000,
                workers=1,
            )
