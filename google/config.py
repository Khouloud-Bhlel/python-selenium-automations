import os
from pathlib import Path

class DatabaseConfig:    
    # Default database settings
    DEFAULT_DB_NAME = "form_submissions.db"
    DEFAULT_DB_PATH = os.path.join(os.getcwd(), DEFAULT_DB_NAME)
    
    # Connection settings
    CONNECTION_TIMEOUT = 30  # seconds
    MAX_RETRY_ATTEMPTS = 3
    RETRY_DELAY = 1  # seconds between retries
    
    # Table configurations
    TABLES = {
        'submissions': {
            'name': 'submissions',
            'primary_key': 'id',
            'auto_increment': True
        }
    }
    
    @classmethod
    def get_db_path(cls, custom_path: str = None, environment: str = "development") -> str:
        if custom_path:
            return custom_path
            
        # Environment-specific database paths
        if environment == "test":
            return os.path.join(os.getcwd(), "test_form_submissions.db")
        elif environment == "production":
            # Use a more permanent location for production
            app_data = os.path.expanduser("~")
            db_dir = os.path.join(app_data, "selenium_automation")
            os.makedirs(db_dir, exist_ok=True)
            return os.path.join(db_dir, cls.DEFAULT_DB_NAME)
        else:  # development
            return cls.DEFAULT_DB_PATH
    
    @classmethod
    def get_connection_string(cls, db_path: str = None) -> str:
        if not db_path:
            db_path = cls.DEFAULT_DB_PATH
        return f"sqlite:///{db_path}"

class AppConfig:
    
    # Environment settings
    ENVIRONMENT = os.getenv("SELENIUM_ENV", "development")
    DEBUG = os.getenv("DEBUG", "False").lower() == "true"
    
    # Logging configuration
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    LOG_FILE = os.path.join(os.getcwd(), "automation.log")
    
    # Selenium settings
    SELENIUM_TIMEOUT = 10
    SELENIUM_IMPLICIT_WAIT = 5
    SELENIUM_PAGE_LOAD_TIMEOUT = 30
    
    # Form submission settings
    FORM_RETRY_ATTEMPTS = 2
    FORM_RETRY_DELAY = 1  
    
    # Database settings (using DatabaseConfig)
    DATABASE = {
        'path': DatabaseConfig.get_db_path(environment=ENVIRONMENT),
        'timeout': DatabaseConfig.CONNECTION_TIMEOUT,
        'max_retries': DatabaseConfig.MAX_RETRY_ATTEMPTS
    }

# Configuration instances for easy import
db_config = DatabaseConfig()
app_config = AppConfig()

# Convenience function to get database path
def get_database_path(environment: str = None) -> str:
    env = environment or app_config.ENVIRONMENT
    return DatabaseConfig.get_db_path(environment=env)
