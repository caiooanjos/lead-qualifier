"""
Módulo de regras de negócio e classificação de leads.
Avalia de forma progressiva o status da licença e a qualidade do site para gerar um score.
"""
import logging
from config import VALID_STATUS

logger = logging.getLogger(__name__)

def normalizar_status(status: str | None) -> str:
    """Limpa e normaliza o status da licença, validando contra as constantes permitidas."""
    if not status:
        return "desconhecido"
    
    status_limpo = str(status).strip().lower()
    if status_limpo not in VALID_STATUS:
        return "desconhecido"
        
    return status_limpo

def definir_prospectar(dominio: str | None, site_ok: bool, em_construcao: bool) -> str:
    """Verifica se o lead cumpre os requisitos essenciais para prospecção."""
    if not dominio:
        return "Não"
    if not site_ok:
        return "Não"
    if em_construcao:
        return "Não"
        
    return "Sim"

def definir_tipo_prospeccao(status: str, prospectar: str) -> str:
    """Direciona a abordagem que será usada pela equipe de vendas de acordo com sua licença."""
    if prospectar != "Sim":
        return "Nenhum"
        
    if status == "active":
        return "Otimização de Site"
    elif status == "free":
        return "Nova Licença"
    elif status == "inactive":
        return "Reativação / Otimização"
        
    return "Revisar"

def calcular_score(dominio: str | None, site_ok: bool, em_construcao: bool, status: str) -> int:
    """Calcula progressivamente a nota de saúde do lead de 0 a 100 baseando-se no cenário."""
    score = 0
    
    # Validações estruturais do site
    if not dominio:
        return 0
        
    score += 20
    
    # Se o site não abrir, corta precocemente e retorna apenas os 20 do domínio
    if not site_ok:
        return score
        
    score += 25
    
    if not em_construcao:
        score += 20
        
    # Agregação de bônus baseada no status de negócio
    if status == "active":
        score += 20
    elif status == "free":
        score += 10
    elif status == "inactive":
        score += 12
        
    # Limitador agressivo exigido pelas regras de negócio
    if em_construcao:
        score = min(score, 10)
        
    return min(score, 100)

def definir_status_contato(prospectar: str, telefone_encontrado: bool = False) -> str:
    """Define a etapa atual de contato do funil para o lead."""
    if prospectar != "Sim":
        return "Não Prospectar"
        
    if telefone_encontrado:
        return "Pronto para Prospectar"
        
    return "Buscar Telefone Manual"

def definir_motivo(dominio: str | None, site_ok: bool, em_construcao: bool, status: str, prospectar: str) -> str:
    """Atribui razões legíveis (em português) detalhando a classificação do lead."""
    if not dominio:
        return "Sem domínio"
    if not site_ok:
        return "Site fora do ar"
    if em_construcao:
        return "Site em construção"
        
    if prospectar == "Sim":
        if status == "active":
            return "Lead válido com licença ativa"
        elif status == "free":
            return "Lead válido com licença gratuita"
        elif status == "inactive":
            return "Lead válido com licença inativa"
            
    return "Revisar manualmente"

def gerar_observacoes(site_result: dict, status_normalizado: str) -> str:
    """Compila os avisos levantados durante a checagem que merecem avaliação extra."""
    obs = []
    
    erro_site = site_result.get("erro")
    if erro_site:
        obs.append(f"Erro no site: {erro_site}")
        
    if site_result.get("em_construcao"):
        obs.append("Aviso: Site aparenta estar em construção")
        
    if status_normalizado == "desconhecido":
        obs.append("Aviso: Status de licença desconhecido")
        
    return " | ".join(obs)
