# Resumen Ejecutivo Distribuidora Gloria

## Descripción
Sistema automatizado de ETL para generación de reportes BI para Gloria Distribuidora.

## Características
- Extracción automática desde SQL Server
- Transformación y limpieza de datos
- Generación de datasets para Power BI
- Ejecución programada semanal (lunes)
- Logging completo de operaciones

## Requisitos
- Python 3.11+
- SQL Server con ODBC Driver 17
- Acceso a base de datos Gloria

## Instalación

### 1. Clonar/Descargar proyecto
```bash
cd Resumen_Ejecutivo_Distribuidora_Gloria
```

### 2. Crear entorno virtual
```bash
python -m venv venv
venv\Scripts\activate  # Windows
```

### 3. Instalar dependencias
```bash
pip install -r requirements.txt
```

### 4. Configurar credenciales
Copiar `.env.example` a `.env` y completar credenciales:
```bash
copy config\credentials.env.example .env
```

## Uso

### Ejecución manual
```bash
python main.py
```

### Configurar ejecución automática
Ejecutar como Administrador:
```bash
scheduler\setup_task_scheduler.bat
```

## Outputs
Los archivos generados se guardan en `data/powerbi/`:
- `gloria_evolutivo_cadena_latest.csv`
- `gloria_evolutivo_cepas_latest.csv`
- `gloria_evolutivo_marca_latest.csv`
- `gloria_datos_completos_latest.csv`
- `resumen_ejecutivo.txt`

## Estructura de Datos

### Evolutivo por Cadena
| Fecha | C_Cadenas | Facturacion_Bruta | Unidades |
|-------|-----------|-------------------|----------|

### Evolutivo por Cepas
| Fecha | Cepas | Facturacion_Bruta | Unidades |
|-------|-------|-------------------|----------|

### Evolutivo por Marca
| Fecha | Marca | Facturacion_Bruta | Unidades |
|-------|-------|-------------------|----------|

## Power BI Integration

### 1. Abrir Power BI Desktop

### 2. Importar datos
- Ir a "Obtener datos" > "Texto/CSV"
- Seleccionar archivos `*_latest.csv` de `data/powerbi/`

### 3. Crear visualizaciones
Para cada gráfico de líneas:
- Eje X: Fecha
- Eje Y: Facturacion_Bruta
- Leyenda: C_Cadenas / Cepas / Marca

### 4. Configurar actualización
- En transformar datos > Configurar origen
- Mantener rutas relativas a los archivos _latest.csv

## Logs
Los logs se guardan en `logs/`:
- `gloria_etl_YYYY-MM-DD.log`: Log general
- `gloria_errors_YYYY-MM-DD.log`: Errores
