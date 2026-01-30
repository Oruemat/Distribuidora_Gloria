"""Cargador de datos para Power BI."""

import pandas as pd
from pathlib import Path
from datetime import datetime
from typing import Dict
from src.utils.logger_config import logger


class PowerBILoader:
    """Cargador de datos optimizado para Power BI."""
    
    def __init__(self, output_dir: str = "data/powerbi"):
        """Inicializa el cargador."""
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def save_for_powerbi(
        self,
        data: Dict[str, pd.DataFrame],
        prefix: str = "gloria"
    ) -> Dict[str, Path]:
        """Guarda DataFrames en formato optimizado para Power BI."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        saved_files = {}
        
        for name, df in data.items():
            try:
                filename = f"{prefix}_{name}_{timestamp}.csv"
                filepath = self.output_dir / filename
                
                df.to_csv(filepath, index=False, encoding='utf-8-sig')
                
                logger.info(f"Guardado {name}: {filepath} ({len(df):,} filas)")
                saved_files[name] = filepath
                
                latest_filename = f"{prefix}_{name}_latest.csv"
                latest_filepath = self.output_dir / latest_filename
                df.to_csv(latest_filepath, index=False, encoding='utf-8-sig')
                
            except Exception as e:
                logger.error(f"Error guardando {name}: {e}")
                raise
        
        return saved_files
    
    def save_summary_report(self, stats: Dict, filename: str = "resumen_ejecutivo.txt") -> Path:
        """Guarda reporte resumen en texto."""
        filepath = self.output_dir / filename
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write("=" * 70 + "\n")
            f.write("RESUMEN EJECUTIVO - DISTRIBUIDORA GLORIA\n")
            f.write("=" * 70 + "\n\n")
            f.write(f"Fecha de generación: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            
            f.write("ESTADÍSTICAS GENERALES:\n")
            f.write("-" * 70 + "\n")
            f.write(f"Total de registros: {stats['total_registros']:,}\n")
            f.write(f"Periodos únicos: {stats['periodos_unicos']}\n")
            f.write(f"Cadenas únicas: {stats['cadenas_unicas']}\n")
            f.write(f"Marcas únicas: {stats['marcas_unicas']}\n")
            f.write(f"Cepas únicas: {stats['cepas_unicas']}\n\n")
            
            f.write("VENTAS:\n")
            f.write("-" * 70 + "\n")
            f.write(f"Facturación total: ${stats['facturacion_total']:,.2f}\n")
            f.write(f"Unidades totales: {stats['unidades_totales']:,}\n")
            f.write(f"Ticket promedio: ${stats['ticket_promedio']:,.2f}\n\n")
            
            f.write("PERIODO:\n")
            f.write("-" * 70 + "\n")
            f.write(f"Desde: {stats['periodo_inicio']}\n")
            f.write(f"Hasta: {stats['periodo_fin']}\n")
        
        logger.info(f"Reporte resumen guardado: {filepath}")
        return filepath
