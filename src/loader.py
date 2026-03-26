"""
Módulo de leitura da license-list.
Testa múltiplos encodings e separadores para garantir a leitura correta.
"""
import logging
from pathlib import Path

import pandas as pd

from config import LICENSE_COLUMNS, DEFAULT_ENCODING, LICENSE_LIST_PATH, LICENSE_REQUIRED_COLUMNS

logger = logging.getLogger(__name__)


def validate_required_columns(df: pd.DataFrame, required_columns: list[str]) -> None:
    """Verifica se todas as colunas obrigatórias estão presentes no DataFrame."""
    missing_cols = [col for col in required_columns if col not in df.columns]
    if missing_cols:
        raise ValueError(
            f"Colunas obrigatórias ausentes no arquivo CSV: {', '.join(missing_cols)}"
        )


def load_license_csv(file_path: Path | None = None) -> pd.DataFrame:
    """Carrega o CSV de licenças testando múltiplos encodings e separadores."""
    file_path = file_path or LICENSE_LIST_PATH

    if not file_path.exists():
        error_msg = f"Arquivo não encontrado: {file_path}"
        logger.error(error_msg)
        raise FileNotFoundError(error_msg)

    required_cols = LICENSE_REQUIRED_COLUMNS

    encodings_to_try = [DEFAULT_ENCODING, "utf-8", "cp1252", "latin-1"]
    separators_to_try = [",", ";", "\t", "|"]

    last_error = None

    for encoding in encodings_to_try:
        for sep in separators_to_try:
            try:
                logger.info(
                    f"Tentando ler: {file_path.name} | encoding={encoding} | sep='{sep}'"
                )
                df = pd.read_csv(file_path, encoding=encoding, sep=sep, dtype=str)
                df.columns = [c.strip() for c in df.columns]
                df = df.fillna("")

                validate_required_columns(df, required_cols)

                logger.info(
                    f"License-list carregada com sucesso: encoding={encoding}, "
                    f"sep='{sep}', {len(df)} registros."
                )
                return df

            except UnicodeDecodeError as e:
                logger.warning(f"Encoding {encoding} falhou: {e}")
                last_error = e
                break  # tenta próximo encoding

            except ValueError as e:
                logger.warning(
                    f"Colunas não bateram com encoding={encoding}, sep='{sep}': {e}"
                )
                last_error = e
                continue

            except Exception as e:
                logger.warning(
                    f"Erro inesperado com encoding={encoding}, sep='{sep}': {e}"
                )
                last_error = e
                continue

    raise ValueError(
        f"Não foi possível ler a license-list com os encodings/separadores testados.\n"
        f"Último erro: {last_error}\n"
        f"Arquivo esperado: {file_path}"
    )
