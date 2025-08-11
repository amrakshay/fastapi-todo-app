import os
import logging.config
from src.constants import DEFAULT_LOGGING_CONFIG_PATH, CUSTOM_LOGGING_CONFIG_PATH, PRIVACERA_LOGGER_NAME, \
    ACCESS_LOGGER_NAME


def setup_logging():
    if os.path.exists(CUSTOM_LOGGING_CONFIG_PATH):
        logging.config.fileConfig(CUSTOM_LOGGING_CONFIG_PATH)
    else:
        logging.config.fileConfig(DEFAULT_LOGGING_CONFIG_PATH)


def get_privacera_logger():
    return logging.getLogger(PRIVACERA_LOGGER_NAME)


def get_access_logger():
    return logging.getLogger(ACCESS_LOGGER_NAME)