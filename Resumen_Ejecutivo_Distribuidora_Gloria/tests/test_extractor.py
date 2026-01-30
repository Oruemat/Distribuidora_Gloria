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
