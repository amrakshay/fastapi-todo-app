import os
import unittest
from unittest.mock import patch
from fastapi import FastAPI
import logging

from src.otel_utils import setup_otel


class TestOtelSetup(unittest.TestCase):

    @patch.dict(os.environ, {"APP_TRACING_ENABLED": "true"})
    @patch('privacera_shield_common.config_utils.get_property_value_boolean')
    @patch('privacera_shield_common.otel.utils.logging_handler.setup_otel_logging_handler')
    @patch('privacera_shield_common.otel.metrics.custom_metrics_manager.CustomMetricsManager')
    @patch('privacera_shield_common.otel.utils.pyroscope_collector.enable_pyroscope')
    def test_setup_otel_with_all_enabled(self, mock_enable_pyroscope, mock_custom_metrics_manager,
                                         mock_setup_otel_logging_handler, mock_get_property_value_boolean):
        # Arrange
        mock_get_property_value_boolean.side_effect = lambda key, default: {
            "otel_enable_log_export": True,
            "otel_enable_custom_metrics": True,
            "otel_enable_fastapi_metrics": True,
            "otel_enable_pyroscope": True
        }.get(key, default)

        logger = logging.getLogger("test_logger")
        app = FastAPI()

        # Act
        setup_otel("test_service", logger, app)

        # Assert
        mock_setup_otel_logging_handler.assert_called_once_with(logger, "test_service")
        mock_custom_metrics_manager.init.assert_called_once_with("test_service")
        mock_custom_metrics_manager.register_fastapi_metrics.assert_called_once_with(app, "test_service")
        mock_enable_pyroscope.assert_called_once_with("test_service", "http://localhost:4040")

    @patch.dict(os.environ, {"APP_TRACING_ENABLED": "false"})
    @patch('privacera_shield_common.config_utils.get_property_value_boolean')
    def test_setup_otel_tracing_disabled(self, mock_get_property_value_boolean):
        # Arrange
        mock_get_property_value_boolean.side_effect = lambda key, default: {
            "otel_enable_log_export": True,
            "otel_enable_custom_metrics": True,
            "otel_enable_fastapi_metrics": True,
            "otel_enable_pyroscope": False
        }.get(key, default)

        logger = logging.getLogger("test_logger")
        app = FastAPI()

        # Act
        setup_otel("test_service", logger, app)

        # Assert
        # Since tracing is disabled, logging handler and metrics should not be initialized
        with patch('privacera_shield_common.otel.utils.logging_handler.setup_otel_logging_handler') as mock_handler:
            mock_handler.assert_not_called()

        with patch('privacera_shield_common.otel.metrics.custom_metrics_manager.CustomMetricsManager') as mock_manager:
            mock_manager.init.assert_not_called()
            mock_manager.register_fastapi_metrics.assert_not_called()

    @patch.dict(os.environ, {"APP_TRACING_ENABLED": "true"})
    @patch('privacera_shield_common.otel.metrics.custom_metrics_manager.CustomMetricsManager')
    @patch('privacera_shield_common.config_utils.get_property_value_boolean')
    def test_setup_otel_with_logging_disabled(self, mock_get_property_value_boolean, mock_custom_metrics_manager):
        # Arrange
        mock_get_property_value_boolean.side_effect = lambda key, default: {
            "otel_enable_log_export": False,
            "otel_enable_custom_metrics": True,
            "otel_enable_fastapi_metrics": True,
            "otel_enable_pyroscope": False
        }.get(key, default)

        logger = logging.getLogger("test_logger")
        app = FastAPI()

        # Act
        setup_otel("test_service", logger, app)

        # Assert
        # Verify logging setup is not called
        with patch('privacera_shield_common.otel.utils.logging_handler.setup_otel_logging_handler') as mock_handler:
            mock_handler.assert_not_called()

        # Ensure custom metrics manager is initialized and FastAPI metrics registered
        mock_custom_metrics_manager.init.assert_called_once_with("test_service")
        mock_custom_metrics_manager.register_fastapi_metrics.assert_called_once_with(app, "test_service")

    @patch.dict(os.environ, {"APP_TRACING_ENABLED": "true"})
    @patch('privacera_shield_common.otel.utils.logging_handler.setup_otel_logging_handler')
    @patch('privacera_shield_common.otel.metrics.custom_metrics_manager.CustomMetricsManager')
    @patch('privacera_shield_common.config_utils.get_property_value_boolean')
    def test_setup_otel_with_metrics_disabled(self, mock_get_property_value_boolean, mock_custom_metrics_manager,
                                              mock_setup_otel_logging_handler):
        # Arrange
        mock_get_property_value_boolean.side_effect = lambda key, default: {
            "otel_enable_log_export": True,
            "otel_enable_custom_metrics": False,
            "otel_enable_fastapi_metrics": True,
            "otel_enable_pyroscope": False
        }.get(key, default)

        logger = logging.getLogger("test_logger")
        app = FastAPI()

        # Act
        setup_otel("test_service", logger, app)

        # Assert
        # Verify logging setup is called
        mock_setup_otel_logging_handler.assert_called_once_with(logger, "test_service")

        # Ensure custom metrics manager is not initialized
        mock_custom_metrics_manager.init.assert_not_called()
        mock_custom_metrics_manager.register_fastapi_metrics.assert_not_called()

    @patch.dict(os.environ, {"APP_TRACING_ENABLED": "true"})
    @patch('privacera_shield_common.otel.utils.logging_handler.setup_otel_logging_handler')
    @patch('privacera_shield_common.otel.metrics.custom_metrics_manager.CustomMetricsManager')
    @patch('privacera_shield_common.otel.utils.pyroscope_collector.enable_pyroscope')
    @patch('privacera_shield_common.config_utils.get_property_value_boolean')
    def test_setup_otel_with_pyroscope_disabled(self, mock_get_property_value_boolean, mock_enable_pyroscope,
                                                mock_custom_metrics_manager, mock_setup_otel_logging_handler):
        # Arrange
        mock_get_property_value_boolean.side_effect = lambda key, default: {
            "otel_enable_log_export": True,
            "otel_enable_custom_metrics": True,
            "otel_enable_fastapi_metrics": True,
            "otel_enable_pyroscope": False
        }.get(key, default)

        logger = logging.getLogger("test_logger")
        app = FastAPI()

        # Act
        setup_otel("test_service", logger, app)

        # Assert
        # Verify logging setup is called
        mock_setup_otel_logging_handler.assert_called_once_with(logger, "test_service")

        # Ensure custom metrics manager is initialized and FastAPI metrics registered
        mock_custom_metrics_manager.init.assert_called_once_with("test_service")
        mock_custom_metrics_manager.register_fastapi_metrics.assert_called_once_with(app, "test_service")

        # Ensure Pyroscope is not enabled
        mock_enable_pyroscope.assert_not_called()
