"""
Módulo para tentar localizar CNPJ no site do cliente.
V1: faz algumas requisições simples (/ , /contato , /privacidade)
e usa regex para extrair o primeiro CNPJ encontrado.
"""
from __future__ import annotations
import re
from typing import Optional, List

import requests

# regex básica de CNPJ (somente dígitos e formatações comuns)
CNPJ_REGEX = re.compile(
    r"\b(\d{2}\.?\d{3}\.?\d{3}/?\d{4}-?\d{2})\b"
)


def _fetch_html(url: str, timeout: int = 8) -> str:
    try:
        resp = requests.get(
            url,
            timeout=timeout,
            headers={"User-Agent": "LeadQualifier/1.0"},
        )
        if resp.status_code in (200, 301, 302):
            return resp.text
    except requests.exceptions.RequestException:
        return ""
    return ""


def encontrar_cnpj_no_site(dominio: str) -> Optional[str]:
    """
    Tenta encontrar um CNPJ em páginas típicas do site.
    Retorna o primeiro CNPJ encontrado (string), ou None.
    """
    if not dominio:
        return None

    base_urls: List[str] = [
        f"https://{dominio}/",
        f"https://{dominio}/contato",
        f"https://{dominio}/contato/",
        f"https://{dominio}/fale-conosco",
        f"https://{dominio}/politica-de-privacidade",
        f"https://{dominio}/politica-de-privacidade/",
        f"http://{dominio}/",
    ]

    for url in base_urls:
        html = _fetch_html(url)
        if not html:
            continue

        match = CNPJ_REGEX.search(html)
        if match:
            cnpj_raw = match.group(1)
            # normalizar: manter apenas dígitos
            cnpj_digits = re.sub(r"\D", "", cnpj_raw)
            if len(cnpj_digits) == 14:
                return cnpj_digits

    return None
