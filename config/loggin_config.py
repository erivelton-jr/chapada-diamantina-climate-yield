import logging
import os

# Logging configuration

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(os.path.join(os.path.dirname(os.path.dirname(__file__)), "logs", "pipeline.log")),
        logging.StreamHandler()  # Also log to console
    ]
)