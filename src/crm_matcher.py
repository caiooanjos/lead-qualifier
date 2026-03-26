"""
Módulo de cruzamento com CRM.
Lê o CSV exportado do CRM com encoding automático e cria índices por Email e Nome.
O CRM não possui coluna de Site, então o match é feito apenas por Email (principal)
e Nome (fallback).
"""
from __future__ import annotations

import csv
import logging
from pathlib import Path
from typing import Dict, List, Optional

from config import CRM_COL_EMAIL, CRM_COL_NOME, CRM_COL_TELEFONE

logger = logging.getLogger(__name__)

CRM_ENCODINGS  = ["utf-8", "utf-8-sig", "latin-1", "cp1252"]
CRM_SEPARATORS = [",", ";", "\t"]


def _read_crm_raw(path: Path) -> List[Dict[str, str]]:
    """
    Lê o CSV do CRM tentando múltiplos encodings e separadores.
    Trata o caso em que o arquivo começa com 'sep=,' (exportação Excel/CRM).
    """
    last_error = None
    encodings  = ["utf-8-sig", "utf-8", "latin-1", "cp1252"]
    separators = [",", ";", "\t"]

    for enc in encodings:
        for sep in separators:
            try:
                rows = []
                with path.open("r", encoding=enc, errors="replace", newline="") as f:
                    # Pula a primeira linha se for o marcador sep= do Excel
                    first_line = f.readline()
                    if not first_line.strip().lower().startswith("sep="):
                        f.seek(0)  # não era sep=, volta ao início

                    reader = csv.DictReader(f, delimiter=sep)
                    for row in reader:
                        rows.append({
                            k.strip(): (v or "").strip()
                            for k, v in row.items()
                            if k is not None  # evita colunas None
                        })

                if rows and len(rows[0]) > 1:
                    logger.info(
                        f"CRM lido com sucesso: encoding={enc}, sep='{sep}', "
                        f"{len(rows)} registros."
                    )
                    return rows

            except Exception as e:
                last_error = e
                continue

    raise RuntimeError(
        f"Não foi possível ler o CRM em '{path}'.\nÚltimo erro: {last_error}"
    )



def carregar_e_indexar_crm(path: Path) -> Dict[str, Dict]:
    """
    Lê o CRM e cria índices para busca rápida por Email e Nome.
    Retorna:
    {
        "email": {email_lower: row},
        "nome":  {nome_lower: row},
    }
    """
    rows = _read_crm_raw(path)

    idx_email: Dict[str, Dict[str, str]] = {}
    idx_nome:  Dict[str, Dict[str, str]] = {}

    for row in rows:
        # Tenta ambas as variações (encoding correto ou quebrado)
        email = (
            row.get(CRM_COL_EMAIL) or
            row.get("email") or
            ""
        ).strip().lower()

        nome = (
            row.get(CRM_COL_NOME) or
            row.get("nome") or
            row.get("Name") or
            row.get("name") or
            ""
        ).strip().lower()

        if email:
            idx_email[email] = row
        if nome:
            idx_nome[nome] = row

    logger.info(
        f"CRM indexado: {len(idx_email)} entradas por email, "
        f"{len(idx_nome)} entradas por nome."
    )

    return {"email": idx_email, "nome": idx_nome}


def encontrar_no_crm(
    email: Optional[str],
    dominio: Optional[str],  # mantido para compatibilidade, mas não usado (CRM não tem Site)
    nome: Optional[str],
    index: Dict[str, Dict],
) -> Optional[Dict[str, str]]:
    """
    Tenta encontrar o lead no CRM:
    1. Email (mais confiável)
    2. Nome (fallback)
    """
    idx_email = index.get("email") or {}
    idx_nome  = index.get("nome") or {}

    if email:
        match = idx_email.get(email.strip().lower())
        if match:
            return match

    if nome:
        match = idx_nome.get(nome.strip().lower())
        if match:
            return match

    return None


def extrair_telefone_crm(crm_row: Dict[str, str]) -> str:
    """Extrai o telefone do registro CRM usando os nomes reais da coluna."""
    return (
        crm_row.get(CRM_COL_TELEFONE) or
        crm_row.get("telefone") or
        crm_row.get("Phone") or
        crm_row.get("phone") or
        ""
    ).strip()
