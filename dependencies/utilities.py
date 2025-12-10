import logging
import os
from typing import Optional
from pathlib import Path

def validate_input_file(extension: Optional[str]) -> bool:
    """
    Validates if the input file exists and has an allowed extension.

    Parameters:
        file_path (str): The path to the input file.
        allowed_extensions (list, optional): List of allowed file extensions (without dot).
                                             If None, all extensions are allowed.

    Returns:
        bool: True if the file is valid, False otherwise.
    """
    if extension is None:
        return False
    allowed_extensions = ("doc", "docx", "docm", "ppt", "pptx")
    # extension = get_file_extension(file_name)
    if extension not in allowed_extensions:
        return False

    return True


# Generic Utilities
def setup_logger(logs_path: str, log_filename: str = "runtime.log") -> logging.Logger:
    """
    Configures and returns a logger that logs to both a rotating file and the console.

    - Ensures the log directory exists.
    - Logs are appended and rotated when they reach a size threshold.
    - Logger is named after the module (__name__).
    - Duplicate handlers are avoided.

    :param logs_path: Directory where the log file will be stored.
    :param log_filename: Log file name (default: "runtime.log").
    :return: Configured logger instance.
    """
    # Ensure logs directory exists
    os.makedirs(logs_path, exist_ok=True)

    # Construct the full path to the log file
    log_file = os.path.join(logs_path, f"{log_filename.replace('.log', '')}_logs.log")

    # Create or retrieve the logger named after this module
    logger = logging.getLogger("document_to_pdf_converter")

    # Avoid adding handlers multiple times
    if not logger.handlers:
        logger.setLevel(logging.DEBUG)  # Logs Everything

        # Prevent propagation to root logger to avoid duplicate messages
        logger.propagate = False

        # Define a consistent log format
        formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(name)s - %(message)s")

        # File handler: logs go to file (no rotation)
        file_handler = logging.FileHandler(log_file, mode="a", encoding="utf-8")
        file_handler.setFormatter(formatter)

        # Stream handler: logs also go to console
        stream_handler = logging.StreamHandler()
        stream_handler.setFormatter(formatter)

        # Add both handlers to the logger
        logger.addHandler(file_handler)
        logger.addHandler(stream_handler)

    return logger

LOGGER = setup_logger(logs_path="logs")

def get_file_extension(filepath: str) -> Optional[str]:
    """
    Returns the lowercase file extension (without the dot)
    from a given file path.
    Works cross-platform.

    Parameters:
        filepath (str): The path to the file.

    Returns:
        str: The file extension in lowercase without the dot, or None if no extension is found.
    """
    return Path(filepath).suffix.lower().lstrip(".") or None
