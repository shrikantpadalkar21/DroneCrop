import logging
import sys
from datetime import datetime

def setup_logging():
    logger = logging.getLogger("DroneCrop")
    logger.setLevel(logging.DEBUG)  # Capture everything

    formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')

    # Level 0: Info (Console)
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)

    # Level 1: Debug (File) - New file each run
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    file_handler = logging.FileHandler(f"logs/debug_{timestamp}.log")
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)

    logger.addHandler(console_handler)
    logger.addHandler(file_handler)
    return logger