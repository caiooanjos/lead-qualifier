"""
Módulo responsável por construir o formato final e exportar os dados para CSV.
"""
import logging
from pathlib import Path
import pandas as pd

from config import OUTPUT_COLUMNS, LEADS_V1_PATH, DEFAULT_ENCODING

logger = logging.getLogger(__name__)

def build_output_dataframe(records: list[dict]) -> pd.DataFrame:
    """Cria e formata o DataFrame final garantindo todas as colunas de OUTPUT_COLUMNS."""
    df = pd.DataFrame(records)
    
    # Adicionar colunas ausentes
    for col in OUTPUT_COLUMNS:
        if col not in df.columns:
            df[col] = ""
            
    # Garantir a ordem exata das colunas
    df = df[OUTPUT_COLUMNS]
    return df

def export_leads_csv(records: list[dict], output_path: Path | None = None) -> Path:
    """Processa a lista de dicionários e exporta para o CSV final."""
    output_path = output_path or LEADS_V1_PATH
    
    if not records:
        logger.warning("A lista de registros está vazia. O arquivo CSV final pode estar vazio.")
        
    df = build_output_dataframe(records)
    
    # Garante que as pastas para a saída existam
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    logger.info(f"Exportando arquivo final para: {output_path}")
    df.to_csv(output_path, index=False, encoding=DEFAULT_ENCODING)
    logger.info(f"Exportação concluída. Total de registros salvos: {len(df)}")
    
    return output_path
