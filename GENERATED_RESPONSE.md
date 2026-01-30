# RESUMEN EJECUTIVO DISTRIBUIDORA GLORIA

```
project_structure/
├── src/
│   ├── __init__.py
│   ├── extractors/
│   │   ├── __init__.py
│   │   └── sql_extractor.py
│   ├── transformers/
│   │   ├── __init__.py
│   │   └── data_processor.py
│   ├── loaders/
│   │   ├── __init__.py
│   │   └── powerbi_loader.py
│   └── utils/
│       ├── __init__.py
│       ├── config.py
│       └── logger_config.py
├── config/
│   ├── config.yaml
│   └── credentials.env.example
├── data/
│   ├── raw/
│   ├── processed/
│   └── powerbi/
├── powerbi/
│   └── template_resumen_ejecutivo.pbix
├── logs/
├── tests/
│   └── test_extractor.py
├── scheduler/
│   ├── run_weekly.py
│   └── setup_task_scheduler.bat
├── docs/
│   ├── README.md
│   └── analisis_datos.txt
├── requirements.txt
├── setup.py
├── main.py
└── prompt_original.txt
```

---

## prompt_original.txt

```txt
PROMPT ORIGINAL - RESUMEN EJECUTIVO DISTRIBUIDORA GLORIA
═══════════════════════════════════════════════════════════════

CONEXIÓN BASE DE DATOS:
- Servidor: DESKTOP-KMJE603\sqlexpress
- Autenticación: SQL Server Authentication
- Usuario: Mathias
- Contraseña: Math.18102001
- Base de datos: Gloria
- Tabla: [Gloria].[dbo].[Historico_Formateado]

CONTEXTO:
Esta tabla contiene las ventas de productos del negocio Gloria Distribuidora.
Contiene información histórica de ventas.

ESTRUCTURA DE DATOS:
- C_Cadenas: Nombre de la cadena de distribución
- P_Año: Año de la venta
- P_Mes: Mes textual
- Nro_Mes: Número del mes
- Periodo: YYYYMM formato
- X_Codigo_de_barra: Código EAN del producto
- Z_Sku_Descripcion: Descripción del SKU
- Proveedor: Empresa proveedora
- Familia: Familia de producto
- Categoria: Categoría de producto
- Cepas: Tipo de cepa (vinos)
- Marca: Marca del producto
- Procedencia: País de origen
- Unidades: Cantidad vendida
- Facturacion_Bruta: Monto bruto facturado
- C_PROVEEDOR: Código proveedor
- Precio_unit: Precio unitario

REQUERIMIENTOS POWER BI:
1. Gráfico de líneas: Evolutivo de ventas de Facturación bruta por Cadena
2. Gráfico de líneas: Evolutivo de ventas de Facturación bruta por Cepas
3. Gráfico de líneas: Evolutivo de ventas de Facturación bruta por Marca

AUTOMATIZACIÓN:
- Ejecutar reporte cada lunes
- Actualizar datos automáticamente
- Generar logs de ejecución

PROYECTO: Resumen Ejecutivo Distribuidora Gloria
```

---

## src/__init__.py

```python
"""
Resumen Ejecutivo Distribuidora Gloria
Automatización de reportes BI
"""

__version__ = "1.0.0"
__author__ = "Consultorio IT"
```

---

## src/utils/logger_config.py

```python
"""Configuración de logging para el proyecto."""

from loguru import logger
import sys
from pathlib import Path


def setup_logger():
    """Configura el sistema de logging."""
    
    # Crear directorio de logs
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    
    # Remover handler por defecto
    logger.remove()
    
    # Console handler
    logger.add(
        sys.stdout,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> - <level>{message}</level>",
        level="INFO"
    )
    
    # File handler - INFO
    logger.add(
        "logs/gloria_etl_{time:YYYY-MM-DD}.log",
        rotation="500 MB",
        retention="30 days",
        level="INFO",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function} - {message}"
    )
    
    # File handler - ERROR
    logger.add(
        "logs/gloria_errors_{time:YYYY-MM-DD}.log",
        rotation="100 MB",
        retention="90 days",
        level="ERROR",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}"
    )
    
    return logger


# Instancia global
logger = setup_logger()
```

---

## src/utils/config.py

```python
"""Gestión de configuración del proyecto."""

import os
import yaml
from pathlib import Path
from typing import Dict, Any
from dotenv import load_dotenv


class Config:
    """Clase para gestionar configuración del proyecto."""
    
    def __init__(self):
        """Inicializa configuración."""
        load_dotenv()
        self.config_path = Path("config/config.yaml")
        self.config = self._load_config()
    
    def _load_config(self) -> Dict[str, Any]:
        """
        Carga configuración desde archivo YAML.
        
        Returns:
            Dict con configuración
        """
        if not self.config_path.exists():
            raise FileNotFoundError(f"Archivo de configuración no encontrado: {self.config_path}")
        
        with open(self.config_path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
    
    def get_db_connection_string(self) -> str:
        """
        Genera connection string para SQL Server.
        
        Returns:
            Connection string
        """
        server = os.getenv("DB_SERVER")
        database = os.getenv("DB_NAME")
        username = os.getenv("DB_USER")
        password = os.getenv("DB_PASSWORD")
        
        return (
            f"mssql+pyodbc://{username}:{password}@{server}/{database}"
            f"?driver=ODBC+Driver+17+for+SQL+Server"
        )
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        Obtiene valor de configuración.
        
        Args:
            key: Clave de configuración (soporta notación punto)
            default: Valor por defecto
            
        Returns:
            Valor de configuración
        """
        keys = key.split('.')
        value = self.config
        
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
            else:
                return default
        
        return value if value is not None else default


# Instancia global
config = Config()
```

---

## src/extractors/__init__.py

```python
"""Módulo de extractores de datos."""

from .sql_extractor import SQLExtractor

__all__ = ['SQLExtractor']
```

---

## src/extractors/sql_extractor.py

```python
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
```

---

## src/transformers/__init__.py

```python
"""Módulo de transformación de datos."""

from .data_processor import DataProcessor

__all__ = ['DataProcessor']
```

---

## src/transformers/data_processor.py

```python
"""Procesador y transformador de datos."""

import pandas as pd
from typing import Dict, List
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
        
        # Remover duplicados
        df_clean = df_clean.drop_duplicates()
        logger.info(f"Removidos {initial_rows - len(df_clean)} duplicados")
        
        # Convertir tipos de datos
        df_clean['P_Año'] = pd.to_numeric(df_clean['P_Año'], errors='coerce')
        df_clean['Nro_Mes'] = pd.to_numeric(df_clean['Nro_Mes'], errors='coerce')
        df_clean['Periodo'] = pd.to_numeric(df_clean['Periodo'], errors='coerce')
        df_clean['Unidades'] = pd.to_numeric(df_clean['Unidades'], errors='coerce')
        df_clean['Facturacion_Bruta'] = pd.to_numeric(df_clean['Facturacion_Bruta'], errors='coerce')
        df_clean['Precio_unit'] = pd.to_numeric(df_clean['Precio_unit'], errors='coerce')
        
        # Remover registros con valores nulos críticos
        critical_columns = ['C_Cadenas', 'Periodo', 'Facturacion_Bruta']
        df_clean = df_clean.dropna(subset=critical_columns)
        
        # Rellenar nulos en campos opcionales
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
            'ticket_promedio': df['Facturacion_Bruta'].sum() / df['Unidades'].sum(),
            'periodo_inicio': df['Periodo'].min(),
            'periodo_fin': df['Periodo'].max()
        }
        
        return stats
```

---

## src/loaders/__init__.py

```python
"""Módulo de cargadores de datos."""

from .powerbi_loader import PowerBILoader

__all__ = ['PowerBILoader']
```

---

## src/loaders/powerbi_loader.py

```python
"""Cargador de datos para Power BI."""

import pandas as pd
from pathlib import Path
from datetime import datetime
from typing import Dict
from src.utils.logger_config import logger


class PowerBILoader:
    """Cargador de datos optimizado para Power BI."""
    
    def __init__(self, output_dir: str = "data/powerbi"):
        """
        Inicializa el cargador.
        
        Args:
            output_dir: Directorio de salida
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def save_for_powerbi(
        self,
        data: Dict[str, pd.DataFrame],
        prefix: str = "gloria"
    ) -> Dict[str, Path]:
        """
        Guarda DataFrames en formato optimizado para Power BI.
        
        Args:
            data: Diccionario con nombre y DataFrame
            prefix: Prefijo para archivos
            
        Returns:
            Diccionario con rutas de archivos guardados
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        saved_files = {}
        
        for name, df in data.items():
            try:
                # Formato CSV para Power BI (mejor compatibilidad)
                filename = f"{prefix}_{name}_{timestamp}.csv"
                filepath = self.output_dir / filename
                
                df.to_csv(filepath, index=False, encoding='utf-8-sig')
                
                logger.info(f"Guardado {name}: {filepath} ({len(df):,} filas)")
                saved_files[name] = filepath
                
                # Guardar también versión latest
                latest_filename = f"{prefix}_{name}_latest.csv"
                latest_filepath = self.output_dir / latest_filename
                df.to_csv(latest_filepath, index=False, encoding='utf-8-sig')
                
            except Exception as e:
                logger.error(f"Error guardando {name}: {e}")
                raise
        
        return saved_files
    
    def save_summary_report(self, stats: Dict, filename: str = "resumen_ejecutivo.txt") -> Path:
        """
        Guarda reporte resumen en texto.
        
        Args:
            stats: Diccionario con estadísticas
            filename: Nombre del archivo
            
        Returns:
            Ruta del archivo guardado
        """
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
```

---

## config/config.yaml

```yaml
# Configuración Resumen Ejecutivo Distribuidora Gloria

database:
  server: "DESKTOP-KMJE603\\sqlexpress"
  database: "Gloria"
  table: "[Gloria].[dbo].[Historico_Formateado]"
  timeout: 30

processing:
  remove_duplicates: true
  handle_nulls: true
  critical_columns:
    - C_Cadenas
    - Periodo
    - Facturacion_Bruta

output:
  format: "csv"
  encoding: "utf-8-sig"
  directory: "data/powerbi"
  keep_history: true
  retention_days: 90

powerbi:
  datasets:
    - name: "evolutivo_cadena"
      description: "Evolutivo ventas por Cadena"
    - name: "evolutivo_cepas"
      description: "Evolutivo ventas por Cepas"
    - name: "evolutivo_marca"
      description: "Evolutivo ventas por Marca"

logging:
  level: "INFO"
  retention_days: 30
  max_file_size: "500 MB"

scheduler:
  frequency: "weekly"
  day: "monday"
  time: "08:00"
  timezone: "America/Asuncion"
```

---

## config/credentials.env.example

```env
# SQL Server Credentials
DB_SERVER=DESKTOP-KMJE603\sqlexpress
DB_NAME=Gloria
DB_USER=Mathias
DB_PASSWORD=Math.18102001

# Azure Key Vault (opcional para producción)
# AZURE_KEY_VAULT_URL=https://your-vault.vault.azure.net/

# Email Notifications (opcional)
# SMTP_SERVER=smtp.gmail.com
# SMTP_PORT=587
# SMTP_USER=your-email@gmail.com
# SMTP_PASSWORD=your-app-password
# NOTIFICATION_EMAIL=team@company.com
```

---

## main.py

```python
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
```

---

## scheduler/run_weekly.py

```python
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
```

---

## scheduler/setup_task_scheduler.bat

```batch
@echo off
REM Script para configurar tarea programada en Windows

SET TASK_NAME=GloriaResumenEjecutivo
SET SCRIPT_PATH=%~dp0run_weekly.py
SET PYTHON_PATH=python

echo ============================================
echo Configurando Tarea Programada
echo ============================================
echo.

REM Eliminar tarea existente si existe
schtasks /Delete /TN "%TASK_NAME%" /F 2>nul

REM Crear nueva tarea - Ejecutar cada lunes a las 08:00
schtasks /Create /TN "%TASK_NAME%" /TR "\"%PYTHON_PATH%\" \"%SCRIPT_PATH%\"" /SC WEEKLY /D MON /ST 08:00 /RU SYSTEM

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ============================================
    echo Tarea programada creada exitosamente
    echo Nombre: %TASK_NAME%
    echo Frecuencia: Cada Lunes a las 08:00
    echo ============================================
) else (
    echo.
    echo ERROR: No se pudo crear la tarea programada
    echo Ejecute este script como Administrador
)

echo.
pause
```

---

## tests/test_extractor.py

```python
"""Tests para el módulo extractor."""

import pytest
import pandas as pd
from src.extractors.sql_extractor import SQLExtractor


@pytest.fixture
def extractor():
    """Fixture para SQLExtractor."""
    return SQLExtractor()


def test_connection(extractor):
    """Test de conexión a base de datos."""
    try:
        extractor.connect()
        assert extractor.engine is not None
    finally:
        extractor.disconnect()


def test_extract_historico(extractor):
    """Test de extracción de datos históricos."""
    try:
        extractor.connect()
        df = extractor.extract_historico()
        
        assert isinstance(df, pd.DataFrame)
        assert len(df) > 0
        assert 'C_Cadenas' in df.columns
        assert 'Facturacion_Bruta' in df.columns
        
    finally:
        extractor.disconnect()


def test_data_types(extractor):
    """Test de tipos de datos extraídos."""
    try:
        extractor.connect()
        df = extractor.extract_historico()
        
        # Verificar columnas críticas
        assert 'P_Año' in df.