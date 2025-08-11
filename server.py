import uvicorn
from privacera_shield_common import config_utils

from src.app_utils import ensure_log_files_exist, load_config_properties


def main():
    """
    Main function to start the todo-portal application server

    :return: None
    """
    # Ensure log files exist
    ensure_log_files_exist()

    # Load the configuration file
    load_config_properties()

    # Retrieve the host address from the configuration, defaulting to "0.0.0.0" if not specified
    host = config_utils.get_property_value("server.host", "0.0.0.0")

    # Retrieve the port number from the configuration, defaulting to 8000 if not specified
    port = config_utils.get_property_value_int("server.port", 8000)

    # Retrieve the number of Uvicorn workers from the configuration, defaulting to 1 if not specified
    workers = config_utils.get_property_value_int("server.uvicorn.workers", 1)

    # Run the Uvicorn server with the specified app, host, port, and number of workers
    uvicorn.run(
        app="main:app",
        host=host,
        port=port,
        workers=workers,
    )


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"Error starting server: {e}")