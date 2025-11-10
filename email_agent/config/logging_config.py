import logging
import os
from enum import Enum

class LogLevel(str, Enum):
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"

def setup_logging() -> None:
    """
    Initialize simple console logging configuration.
    Log level can be set via LOG_LEVEL environment variable.
    """
    log_level = os.getenv("LOG_LEVEL", "INFO")
    
    logging.basicConfig(
        level=log_level,
        # format='%(asctime)s [%(levelname)s] %(message)s',
        # datefmt='%Y-%m-%d %H:%M:%S'
        format='%(message)s'
    )
