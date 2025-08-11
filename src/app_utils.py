import os
from privacera_shield_common import config_utils
from src.logging_config import get_privacera_logger

logger = get_privacera_logger()


def ensure_log_files_exist():
    """
    Ensure log files and directories exist
    """
    log_dir = "logs"
    os.makedirs(log_dir, exist_ok=True)
    
    # Create log files if they don't exist
    log_files = ["logs/app.log", "logs/access.log"]
    
    for log_file in log_files:
        if not os.path.exists(log_file):
            try:
                with open(log_file, 'a'):
                    pass
                logger.info(f"Created log file: {log_file}")
            except Exception as e:
                logger.warning(f"Could not create log file {log_file}: {e}")


def load_config_properties():
    """
    Load configuration properties from files
    """
    try:
        # Load default properties first
        default_config_path = "conf/default-config.properties"
        if os.path.exists(default_config_path):
            config_utils.load_config_file(default_config_path)
            logger.info(f"Loaded default configuration from {default_config_path}")
        
        # Load custom properties if they exist
        custom_config_path = "cust-conf/config.properties"
        if os.path.exists(custom_config_path):
            config_utils.load_config_file(custom_config_path)
            logger.info(f"Loaded custom configuration from {custom_config_path}")
        
        # Load global properties if they exist
        global_config_path = "cust-conf/application-global.properties"
        if os.path.exists(global_config_path):
            config_utils.load_config_file(global_config_path)
            logger.info(f"Loaded global configuration from {global_config_path}")
            
    except Exception as e:
        logger.error(f"Error loading configuration properties: {e}")
        raise





def get_user_by_email(tenant_id: str, user_role: str, email: str) -> dict:
    """
    Simplified user lookup function
    
    In a real application, this would query a user database.
    For the todo app, we'll return a mock user.
    """
    # Generate a simple user ID based on email hash
    user_id = hash(email) % 10000
    
    return {
        "id": user_id,
        "username": email.split("@")[0],
        "email": email,
        "role": user_role,
        "tenant_id": tenant_id
    } 