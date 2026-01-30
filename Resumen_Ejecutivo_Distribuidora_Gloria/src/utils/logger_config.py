"""Configuración de logging para el proyecto."""

from loguru import logger
import sys
from pathlib import Path


def setup_logger():
    """Configura el sistema de logging."""
    
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    
    logger.remove()
    
    logger.add(
        sys.stdout,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> - <level>{message}</level>",
        level="INFO"
    )
    
    logger.add(
        "logs/gloria_etl_{time:YYYY-MM-DD}.log",
        rotation="500 MB",
        retention="30 days",
        level="INFO",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function} - {message}"
    )
    
    logger.add(
        "logs/gloria_errors_{time:YYYY-MM-DD}.log",
        rotation="100 MB",
        retention="90 days",
        level="ERROR",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}"
    )
    
    return logger



logger = setup_logger()
