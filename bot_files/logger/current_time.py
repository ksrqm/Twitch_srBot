from bot_files.logger.setup import get_logger


def log_time(message):          # deprecated: use log_returns.*
    get_logger("sys").info(message)