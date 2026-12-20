import logging
import sys

SENSITIVE_KEYS = {"password", "token", "secret", "authorization", "api_key"}


def configure_logging(level: str = "INFO") -> logging.Logger:
    logger = logging.getLogger("farmos")
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        formatter = logging.Formatter(
            "%(asctime)s level=%(levelname)s logger=%(name)s msg=%(message)s"
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    logger.setLevel(getattr(logging, level.upper(), logging.INFO))
    return logger


def redact_dict(data: dict) -> dict:
    return {k: ("***" if k.lower() in SENSITIVE_KEYS else v) for k, v in data.items()}
