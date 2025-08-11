import os
from functools import lru_cache

from fastapi import FastAPI
from privacera_shield_common import config_utils
import logging


@lru_cache
def is_app_tracing_enabled():
    return os.environ.get("APP_TRACING_ENABLED", "false").lower() == "true"


@lru_cache
def is_otel_log_export_enabled():
    return is_app_tracing_enabled() and \
        config_utils.get_property_value_boolean("otel_enable_log_export", "false")


@lru_cache
def is_lru_cache_metrics_enabled():
    return is_app_tracing_enabled() and \
        config_utils.get_property_value_boolean("otel_enable_custom_metrics", "false") and \
        config_utils.get_property_value_boolean("otel_enable_lru_cache_metrics", "false")


def setup_otel(service_name: str, logger: logging.Logger, app: FastAPI) -> None:
    """
    Sets up OpenTelemetry (OTEL) configurations including log export, custom metrics, FastAPI metrics, and Pyroscope profiling.

    Args:
        service_name (str): The name of the service to be used for OTEL configurations.
        logger (logging.Logger): The logger instance to be used for setting up OTEL logging.
        app (FastAPI): The FastAPI application instance to register metrics with.

    Returns:
        None
    """

    logger.info(f"Setting up OTEL configurations for service: {service_name}")

    # Enable OTEL log export if configured
    enable_log_export = config_utils.get_property_value_boolean("otel_enable_log_export", "false")
    if enable_log_export:
        logger.info("OTEL log export is enabled. Setting up OTEL logging handler.")
        from privacera_shield_common.otel.utils.logging_handler import setup_otel_logging_handler
        setup_otel_logging_handler(logger, service_name)
    else:
        logger.info("OTEL log export is disabled.")

    # Enable custom metrics if configured
    enable_custom_metrics = config_utils.get_property_value_boolean("otel_enable_custom_metrics", "false")
    if enable_custom_metrics:
        logger.info("Custom metrics are enabled. Initializing CustomMetricsManager.")
        from privacera_shield_common.otel.metrics.custom_metrics_manager import CustomMetricsManager
        CustomMetricsManager.init(service_name)

        # Enable FastAPI metrics if configured
        enable_fastapi_metrics = config_utils.get_property_value_boolean("otel_enable_fastapi_metrics", "false")
        if enable_fastapi_metrics:
            logger.info("FastAPI metrics are enabled. Registering FastAPI metrics.")
            CustomMetricsManager.register_fastapi_metrics(app, service_name)
        else:
            logger.info("FastAPI metrics are disabled.")
    else:
        logger.info("Custom metrics are disabled.")

    # Enable Pyroscope profiling if configured
    enable_pyroscope = config_utils.get_property_value_boolean("otel_enable_pyroscope", "false")
    if enable_pyroscope:
        logger.info("Pyroscope profiling is enabled. Setting up Pyroscope collector.")
        from privacera_shield_common.otel.utils.pyroscope_collector import enable_pyroscope
        pyroscope_server_address = config_utils.get_property_value("otel_pyroscope_server_address",
                                                                   "http://localhost:4040")
        enable_pyroscope(service_name, pyroscope_server_address)
    else:
        logger.info("Pyroscope profiling is disabled.")

    logger.info("OTEL setup completed.")
