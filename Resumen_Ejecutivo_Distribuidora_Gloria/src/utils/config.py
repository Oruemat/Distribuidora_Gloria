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
