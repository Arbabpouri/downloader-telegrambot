import logging
import sys

def setup_logger(name: str):
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)

    if logger.handlers:
        return logger

    console_format = logging.Formatter(
        "\033[92m%(asctime)s\033[0m "
        "\033[94m[%(levelname)s]\033[0m "
        "%(name)s:%(lineno)d - %(message)s"
    )

    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(console_format)
    console_handler.setLevel(logging.DEBUG)

    logger.addHandler(console_handler)
    return logger
