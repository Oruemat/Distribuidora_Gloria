"""Script para ejecución programada semanal."""

import sys
from pathlib import Path
from datetime import datetime

# Agregar ruta del proyecto al path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from main import main
from src.utils.logger_config import logger


def run_scheduled():
    """Ejecuta el ETL programado."""
    logger.info("=" * 70)
    logger.info("EJECUCIÓN PROGRAMADA - LUNES")
    logger.info(f"Timestamp: {datetime.now()}")
    logger.info("=" * 70)
    
    exit_code = main()
    
    if exit_code == 0:
        logger.info("Ejecución programada completada exitosamente")
    else:
        logger.error("Ejecución programada finalizó con errores")
    
    return exit_code


if __name__ == "__main__":
    sys.exit(run_scheduled())
