import logging

from app.logging_config import init_logging


def test_init_logging_configures_root_handlers():
    logging.getLogger("dummy").addHandler(logging.NullHandler())
    init_logging(json_logging=True)
    logger = logging.getLogger("dummy")
    assert logger.handlers, "Expected handlers to be configured"