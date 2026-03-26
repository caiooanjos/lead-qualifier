"""
Módulo de enriquecimento de dados de empresa.
V1: classe de porte simples, baseada em fontes futuras (API CNPJ, planilha, etc.).
Por enquanto, retorna 'Desconhecido' ou simula um porte.
"""
from __future__ import annotations
from typing import Literal


Porte = Literal["MEI", "Micro", "Pequena", "Média", "Grande", "Desconhecido"]


def classificar_porte(cnpj: str) -> Porte:
    """
    Placeholder de classificação de porte.
    Ideia futura: consumir API pública (ex: CNPJ.ws) para buscar porte da empresa.[web:49]
    V1: devolve 'Desconhecido' para não travar o pipeline.
    """
    if not cnpj or len(cnpj) != 14 or not cnpj.isdigit():
        return "Desconhecido"  # type: ignore[return-value]

    # Mapeamento simples baseado nos 8 primeiros dígitos (exemplo temporário)
    # Em produção, substitua por API ou base de dados real
    mappings: dict[str, Porte] = {
        "12345678": "MEI",
        "87654321": "Grande",
        "11223344": "Micro",
        "55667788": "Pequena",
        "99988877": "Média",
    }

    prefix = cnpj[:8]
    return mappings.get(prefix, "Desconhecido")  # type: ignore[return-value]
