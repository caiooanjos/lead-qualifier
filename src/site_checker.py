"""
Módulo responsável por verificar o status e o conteúdo de um site.
"""
import logging
import requests
from bs4 import BeautifulSoup

from config import REQUEST_TIMEOUT, USER_AGENT, CONSTRUCTION_KEYWORDS

logger = logging.getLogger(__name__)

def verificar_site(url: str | None) -> dict:
    """Acessa a URL, extrai o título e verifica se o site está ativo ou em construção."""
    resultado = {
        "site_ok": False,
        "status_code": None,
        "em_construcao": False,
        "titulo": "",
        "erro": "",
        "url_final": ""
    }
    
    if not url:
        resultado["url_final"] = url
        resultado["erro"] = "Sem domínio"
        logger.warning("URL não fornecida ou vazia.")
        return resultado
        
    headers = {
        "User-Agent": USER_AGENT
    }
    
    try:
        logger.info(f"Verificando site: {url}")
        
        # Realiza a requisição
        response = requests.get(
            url,
            headers=headers,
            timeout=REQUEST_TIMEOUT,
            allow_redirects=True
        )
        
        resultado["status_code"] = response.status_code
        resultado["url_final"] = response.url
        
        # Validação de status de erro (4xx e 5xx)
        if response.status_code >= 400:
            resultado["erro"] = f"Erro HTTP {response.status_code}"
            logger.warning(f"Site indisponível ({response.status_code}): {url}")
            return resultado
            
        # Site ok!
        resultado["site_ok"] = True
        
        # Parseia o HTML para análises seguintes
        soup = BeautifulSoup(response.text, "html.parser")
        
        # Extrai o título, se houver
        if soup.title and soup.title.string:
            resultado["titulo"] = soup.title.string.strip()
            
        # Analisa o html como minúsculo procurando as palavras-chaves de construção
        html_minusculo = response.text.lower()
        if any(keyword in html_minusculo for keyword in CONSTRUCTION_KEYWORDS):
            resultado["em_construcao"] = True
            logger.info(f"Site indica estar em construção/manutenção: {url}")
            
        logger.info(f"Verificação concluída com sucesso para: {url}")
        
    except requests.exceptions.Timeout:
        resultado["erro"] = "Timeout"
        logger.warning(f"Timeout ao tentar acessar o site: {url}")
        
    except requests.exceptions.ConnectionError:
        resultado["erro"] = "Erro de conexão"
        logger.warning(f"Erro de conexão ao acessar o site: {url}")
        
    except requests.exceptions.RequestException as e:
        resultado["erro"] = f"Erro do tipo {type(e).__name__}"
        logger.warning(f"Erro geral de requisição ao acessar {url}: {e}")
        
    except Exception as e:
        resultado["erro"] = f"Erro inesperado: {type(e).__name__}"
        logger.error(f"Erro inesperado durante verificação do site {url}: {e}")
        
    return resultado
