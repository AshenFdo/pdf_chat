import logging


# logging.basicConfig(
#     level=logging.INFO,
#     format="%(asctime)s |%(levelname)-8s| %(filename)s:%(lineno)d (%(funcName)s) | %(message)s",
#     datefmt="%Y-%m-%d %H:%M:%S",
# )

# logger = logging.getLogger(__name__)

def setup_logger(log_level: str = "INFO") -> logging.Logger:
    """Set up the logger with the specified log level."""
    logger = logging.getLogger("pdf_chat")
    logger.setLevel(log_level)

    # Create console handler and set level to debug
    ch = logging.StreamHandler()
    ch.setLevel(log_level)

    # Create formatter
    formatter = logging.Formatter(
        "%(asctime)s |%(levelname)-8s| %(filename)s:%(lineno)d (%(funcName)s) | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # Add formatter to ch
    ch.setFormatter(formatter)

    # Add ch to logger
    if not logger.handlers:
        logger.addHandler(ch)

    return logger


logger = setup_logger()





if __name__ == "__main__":
    logger = setup_logger()
    logger.info("Logger is set up and ready to use.")
    logger.debug("This is a debug message.")
    logger.info("This is an info message.")
    logger.warning("This is a warning message.")
    logger.error("This is an error message.")