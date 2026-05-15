import logging
import sys
import inspect
from loguru import logger
from loguru._defaults import LOGURU_FORMAT


class InterceptHandler(logging.Handler):
    def emit(self, record: logging.LogRecord):
        try:
            level = logger.level(record.levelname).name
        except ValueError:
            level = record.levelno

        frame, depth = inspect.currentframe(), 0
        while frame and (depth == 0 or frame.f_code.co_filename == logging.__file__):
            frame = frame.f_back
            depth += 1

        logger.opt(depth=depth, exception=record.exc_info).log(level, record.getMessage())


def init_logging(json_logging: bool = True):
    loggers = (logging.getLogger(name) for name in logging.root.manager.loggerDict)
    intercept_handler = InterceptHandler()
    for _logger in loggers:
        _logger.handlers = []
        _logger.addHandler(intercept_handler)

    logger.remove()
    logger.add(
        sys.stdout,
        format="{message}" if json_logging else LOGURU_FORMAT,
        level="INFO" if json_logging else "DEBUG",
        serialize=True if json_logging else False,
        colorize=False if json_logging else True,
        backtrace=False if json_logging else True,
        enqueue=False,
    )
