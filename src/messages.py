"""
Geração da mensagem base de abordagem comercial.
V1: mensagem estática parametrizada.
Opcional: usar Agno/LLM se variável USE_AGNO = True.
"""
from __future__ import annotations
import os

USE_AGNO = os.getenv("USE_AGNO_MESSAGES", "false").lower() == "true"

try:
    if USE_AGNO:
        from agno.agent import Agent
        from agno.models.openai import OpenAIChat

        _agent = Agent(
            model=OpenAIChat(id="gpt-4o-mini"),
            description="Você é um SDR da Meu Mouse que gera mensagens curtas e objetivas de prospecção em português.",
            markdown=False,
        )
    else:
        _agent = None
except Exception:
    _agent = None
    USE_AGNO = False


def _mensagem_estatica(
    nome: str | None,
    dominio: str | None,
    tipo_prospeccao: str,
    status_licenca: str,
    titulo_site: str,
    motivo: str,
    porte: str | None = None,
) -> str:
    nome_txt = nome or "Tudo bem?"
    site_txt = dominio or "seu site"
    tipo_txt = tipo_prospeccao or "Oportunidade"
    porte_txt = f" (porte: {porte})" if porte else ""

    return (
        f"Oi {nome_txt}, tudo bem?\n\n"
        f"Aqui é da Meu Mouse. Estávamos analisando {site_txt}{porte_txt} "
        f"e vimos uma oportunidade de {tipo_txt.lower()}.\n"
        f"Hoje sua licença está como: {status_licenca}. "
        f"Classificamos o lead como '{motivo}'.\n\n"
        f"Se fizer sentido, posso te mostrar rapidamente como melhorar o desempenho do site."
    )


def gerar_mensagem_base(
    nome: str | None,
    dominio: str | None,
    tipo_prospeccao: str,
    status_licenca: str,
    titulo_site: str,
    motivo: str,
    porte: str | None = None,
) -> str:
    """
    Gera a mensagem base. Se USE_AGNO = true e o agente estiver configurado,
    usa LLM; caso contrário, usa template estático.
    """
    if USE_AGNO and _agent is not None:
        contexto = (
            f"Nome: {nome}\n"
            f"Site: {dominio}\n"
            f"Título do site: {titulo_site}\n"
            f"Tipo de Prospecção: {tipo_prospeccao}\n"
            f"Status da Licença: {status_licenca}\n"
            f"Porte: {porte}\n"
            f"Motivo da classificação: {motivo}\n\n"
            "Gere uma mensagem curta (até 4 linhas) para WhatsApp, "
            "em tom consultivo, sem prometer resultados exagerados."
        )
        try:
            res = _agent.run(contexto)
            return str(res).strip()
        except Exception:
            # fallback em caso de erro na IA
            return _mensagem_estatica(
                nome, dominio, tipo_prospeccao, status_licenca, titulo_site, motivo, porte
            )

    return _mensagem_estatica(
        nome, dominio, tipo_prospeccao, status_licenca, titulo_site, motivo, porte
    )
