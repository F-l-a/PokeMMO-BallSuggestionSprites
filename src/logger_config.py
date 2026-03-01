import logging
import os
import configparser

def setup_logging():
    """Configures the root logger based on settings in config.ini."""
    config = configparser.ConfigParser(interpolation=None)
    config.read('config.ini')

    # Determine log level from config
    try:
        debug_enabled = config.getboolean('Logging', 'enable_debug_log')
        log_level = logging.DEBUG if debug_enabled else logging.INFO
    except (configparser.NoSectionError, configparser.NoOptionError):
        log_level = logging.INFO # Default to INFO if config is missing

    log_file = 'debug.log'
    
    # Clear the log file at the beginning of the run
    if os.path.exists(log_file):
        with open(log_file, 'w'):
            pass

    logging.basicConfig(
        level=log_level,
        format='%(asctime)s - %(levelname)s - %(module)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler() 
        ]
    )

    # Log config.ini values
    logging.info("--- CONFIG.INI SETTINGS ---")
    for section in config.sections():
        logging.info(f"[{section}]")
        for key, value in config.items(section):
            logging.info(f"{key} = {value}")
    logging.info("--------------------------")
