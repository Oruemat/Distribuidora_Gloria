"""Script principal de ejecución del ETL."""

import sys
from pathlib import Path
from datetime import datetime
from src.extractors.sql_extractor import SQLExtractor
from src.transformers.data_processor import DataProcessor
from src.loaders.powerbi_loader import PowerBILoader
from src.utils.logger_config import logger
from src.utils.config import config


def main() -> int:
    """
    Ejecuta el proceso ETL completo.
    
    Returns:
        Código de salida (0 = éxito, 1 = error)
    """
    start_time = datetime.now()
    logger.info("=" * 70)
    logger.info("INICIANDO PROCESO ETL - RESUMEN EJECUTIVO GLORIA")
    logger.info("=" * 70)
    
    extractor = SQLExtractor()
    processor = DataProcessor()
    loader = PowerBILoader()
    
    try:
        # FASE 1: EXTRACCIÓN
        logger.info("FASE 1: Extracción de datos")
        extractor.connect()
        df_raw = extractor.extract_historico()
        
        # FASE 2: TRANSFORMACIÓN
        logger.info("FASE 2: Transformación de datos")
        df_clean = processor.clean_data(df_raw)
        df_clean = processor.create_date_column(df_clean)
        
        # Generar agregaciones
        df_cadena = processor.aggregate_by_cadena(df_clean)
        df_cepas = processor.aggregate_by_cepas(df_clean)
        df_marca = processor.aggregate_by_marca(df_clean)
        
        # Obtener estadísticas
        stats = processor.get_summary_stats(df_clean)
        
        # FASE 3: CARGA
        logger.info("FASE 3: Carga de datos")
        datasets = {
            'evolutivo_cadena': df_cadena,
            'evolutivo_cepas': df_cepas,
            'evolutivo_marca': df_marca,
            'datos_completos': df_clean
        }
        
        saved_files = loader.save_for_powerbi(datasets)
        summary_file = loader.save_summary_report(stats)
        
        # Resumen final
        execution_time = (datetime.now() - start_time).total_seconds()
        logger.info("=" * 70)
        logger.info("PROCESO COMPLETADO EXITOSAMENTE")
        logger.info(f"Tiempo de ejecución: {execution_time:.2f} segundos")
        logger.info(f"Archivos generados: {len(saved_files)}")
        logger.info(f"Total registros procesados: {len(df_clean):,}")
        logger.info(f"Facturación total: ${stats['facturacion_total']:,.2f}")
        logger.info("=" * 70)
        
        return 0
        
    except Exception as e:
        logger.error(f"ERROR CRÍTICO: {e}", exc_info=True)
        return 1
        
    finally:
        extractor.disconnect()


if __name__ == "__main__":
    sys.exit(main())
