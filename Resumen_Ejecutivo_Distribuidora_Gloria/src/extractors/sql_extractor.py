"""Extractor de datos desde SQL Server."""

import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from typing import Optional
from src.utils.logger_config import logger
from src.utils.config import config


class SQLExtractor:
    """Extractor de datos desde SQL Server."""
    
    def __init__(self):
        """Inicializa el extractor."""
        self.engine: Optional[Engine] = None
        self.connection_string = config.get_db_connection_string()
    
    def connect(self) -> None:
        """Establece conexión con la base de datos."""
        try:
            self.engine = create_engine(
                self.connection_string,
                pool_pre_ping=True,
                pool_recycle=3600
            )
            logger.info("Conexión a SQL Server establecida")
        except Exception as e:
            logger.error(f"Error al conectar con SQL Server: {e}")
            raise
    
    def disconnect(self) -> None:
        """Cierra la conexión con la base de datos."""
        if self.engine:
            self.engine.dispose()
            logger.info("Conexión a SQL Server cerrada")
    
    def extract_historico(self) -> pd.DataFrame:
        """
        Extrae datos históricos de ventas.
        
        Returns:
            DataFrame con datos históricos
        """
        query = """
        SELECT 
            C_Cadenas,
            P_Año,
            P_Mes,
            Nro_Mes,
            Periodo,
            X_Codigo_de_barra,
            Z_Sku_Descripcion,
            Proveedor,
            Familia,
            Categoria,
            Cepas,
            Marca,
            Procedencia,
            Unidades,
            Facturacion_Bruta,
            C_PROVEEDOR,
            Precio_unit
        FROM [Gloria].[dbo].[Historico_Formateado]
        ORDER BY Periodo DESC, C_Cadenas
        """
        
        try:
            logger.info("Iniciando extracción de datos históricos")
            
            if not self.engine:
                self.connect()
            
            df = pd.read_sql(text(query), self.engine)
            logger.info(f"Extraídos {len(df):,} registros")
            
            return df
            
        except Exception as e:
            logger.error(f"Error en extracción: {e}", exc_info=True)
            raise
    
    def extract_by_period(self, year: int, month: Optional[int] = None) -> pd.DataFrame:
        """
        Extrae datos por periodo específico.
        
        Args:
            year: Año a filtrar
            month: Mes a filtrar (opcional)
            
        Returns:
            DataFrame filtrado
        """
        query = """
        SELECT *
        FROM [Gloria].[dbo].[Historico_Formateado]
        WHERE P_Año = :year
        """
        
        params = {'year': year}
        
        if month:
            query += " AND Nro_Mes = :month"
            params['month'] = month
        
        try:
            logger.info(f"Extrayendo datos para {year}-{month or 'todos'}")
            
            if not self.engine:
                self.connect()
            
            df = pd.read_sql(text(query), self.engine, params=params)
            logger.info(f"Extraídos {len(df):,} registros para el periodo")
            
            return df
            
        except Exception as e:
            logger.error(f"Error en extracción por periodo: {e}", exc_info=True)
            raise
