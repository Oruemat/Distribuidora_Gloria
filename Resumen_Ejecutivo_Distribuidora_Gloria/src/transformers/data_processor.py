"""Procesador y transformador de datos."""

import pandas as pd
from typing import Dict
from src.utils.logger_config import logger


class DataProcessor:
    """Procesador de datos para reportes BI."""
    
    @staticmethod
    def clean_data(df: pd.DataFrame) -> pd.DataFrame:
        """
        Limpia y valida datos.
        
        Args:
            df: DataFrame original
            
        Returns:
            DataFrame limpio
        """
        logger.info("Iniciando limpieza de datos")
        
        df_clean = df.copy()
        initial_rows = len(df_clean)
        
        df_clean = df_clean.drop_duplicates()
        logger.info(f"Removidos {initial_rows - len(df_clean)} duplicados")
        
        df_clean['P_Año'] = pd.to_numeric(df_clean['P_Año'], errors='coerce')
        df_clean['Nro_Mes'] = pd.to_numeric(df_clean['Nro_Mes'], errors='coerce')
        df_clean['Periodo'] = pd.to_numeric(df_clean['Periodo'], errors='coerce')
        df_clean['Unidades'] = pd.to_numeric(df_clean['Unidades'], errors='coerce')
        df_clean['Facturacion_Bruta'] = pd.to_numeric(df_clean['Facturacion_Bruta'], errors='coerce')
        df_clean['Precio_unit'] = pd.to_numeric(df_clean['Precio_unit'], errors='coerce')
        
        critical_columns = ['C_Cadenas', 'Periodo', 'Facturacion_Bruta']
        df_clean = df_clean.dropna(subset=critical_columns)
        
        df_clean['Cepas'] = df_clean['Cepas'].fillna('SIN CEPA')
        df_clean['Marca'] = df_clean['Marca'].fillna('SIN MARCA')
        
        logger.info(f"Datos limpios: {len(df_clean):,} registros finales")
        
        return df_clean
    
    @staticmethod
    def create_date_column(df: pd.DataFrame) -> pd.DataFrame:
        """
        Crea columna de fecha a partir de Periodo.
        
        Args:
            df: DataFrame con columna Periodo
            
        Returns:
            DataFrame con columna Fecha
        """
        logger.info("Creando columna de fecha")
        
        df['Fecha'] = pd.to_datetime(
            df['Periodo'].astype(str),
            format='%Y%m',
            errors='coerce'
        )
        
        return df
    
    @staticmethod
    def aggregate_by_cadena(df: pd.DataFrame) -> pd.DataFrame:
        """
        Agrega ventas por Cadena y Periodo.
        
        Args:
            df: DataFrame limpio
            
        Returns:
            DataFrame agregado
        """
        logger.info("Agregando datos por Cadena")
        
        agg_df = df.groupby(['Fecha', 'C_Cadenas']).agg({
            'Facturacion_Bruta': 'sum',
            'Unidades': 'sum'
        }).reset_index()
        
        agg_df = agg_df.sort_values(['Fecha', 'C_Cadenas'])
        
        return agg_df
    
    @staticmethod
    def aggregate_by_cepas(df: pd.DataFrame) -> pd.DataFrame:
        """
        Agrega ventas por Cepas y Periodo.
        
        Args:
            df: DataFrame limpio
            
        Returns:
            DataFrame agregado
        """
        logger.info("Agregando datos por Cepas")
        
        agg_df = df.groupby(['Fecha', 'Cepas']).agg({
            'Facturacion_Bruta': 'sum',
            'Unidades': 'sum'
        }).reset_index()
        
        agg_df = agg_df.sort_values(['Fecha', 'Cepas'])
        
        return agg_df
    
    @staticmethod
    def aggregate_by_marca(df: pd.DataFrame) -> pd.DataFrame:
        """
        Agrega ventas por Marca y Periodo.
        
        Args:
            df: DataFrame limpio
            
        Returns:
            DataFrame agregado
        """
        logger.info("Agregando datos por Marca")
        
        agg_df = df.groupby(['Fecha', 'Marca']).agg({
            'Facturacion_Bruta': 'sum',
            'Unidades': 'sum'
        }).reset_index()
        
        agg_df = agg_df.sort_values(['Fecha', 'Marca'])
        
        return agg_df
    
    @staticmethod
    def get_summary_stats(df: pd.DataFrame) -> Dict:
        """
        Genera estadísticas resumen de los datos.
        
        Args:
            df: DataFrame limpio
            
        Returns:
            Diccionario con estadísticas
        """
        stats = {
            'total_registros': len(df),
            'periodos_unicos': df['Periodo'].nunique(),
            'cadenas_unicas': df['C_Cadenas'].nunique(),
            'marcas_unicas': df['Marca'].nunique(),
            'cepas_unicas': df['Cepas'].nunique(),
            'facturacion_total': df['Facturacion_Bruta'].sum(),
            'unidades_totales': df['Unidades'].sum(),
            'ticket_promedio': df['Facturacion_Bruta'].sum() / df['Unidades'].sum() if df['Unidades'].sum() > 0 else 0,
            'periodo_inicio': df['Periodo'].min(),
            'periodo_fin': df['Periodo'].max()
        }
        
        return stats
