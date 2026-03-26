"""
Utilitários para extração, limpeza e validação de domínios.
"""
import re
import pandas as pd

def extrair_dominio(texto: str | None) -> str | None:
    """Limpa a string de entrada, extraindo o domínio útil."""
    if pd.isna(texto) or not texto:
        return None
        
    texto = str(texto).strip()
    if not texto:
        return None
        
    # Tenta capturar uma URL com http/https até antes de um espaço ou parêntese
    # Ex: "https://moveletro.com.br(162.214.199.213) Domain Log" -> "https://moveletro.com.br"
    match = re.search(r'(https?://[^\s\(]+)', texto)
    if match:
        return match.group(1).strip()
        
    # Se não houver protocolo, tenta capturar um domínio simples e adiciona o 'https://'
    # Ex: "site.com.br" ou "www.site.com.br" -> "https://site.com.br" ou "https://www.site.com.br"
    match_simple = re.search(r'([a-zA-Z0-9.-]+\.[a-zA-Z]{2,})', texto)
    if match_simple:
        domain = match_simple.group(1).strip()
        return f"https://{domain}"
        
    return None

def dominio_valido(url: str | None) -> bool:
    """Verifica se a URL extraída parece minimamente válida (possui protocolo e corpo de site)."""
    if pd.isna(url) or not url:
        return False
        
    url = str(url).strip()
    
    # Verifica padrão básico string com 'http' 
    if re.match(r'^https?://[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', url):
        return True
        
    return False
