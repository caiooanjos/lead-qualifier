"""
Script principal (V3) para orquestração da qualificação de leads.
"""
import logging
from pathlib import Path

from config import APP_LOG_PATH, CRM_CSV_PATH
from src.loader import load_license_csv
from src.domain_utils import extrair_dominio, dominio_valido
from src.site_checker import verificar_site
from src.classifier import (
    normalizar_status,
    definir_prospectar,
    definir_tipo_prospeccao,
    calcular_score,
    definir_status_contato,
    definir_motivo,
    gerar_observacoes,
)
from src.crm_matcher import carregar_e_indexar_crm, encontrar_no_crm, extrair_telefone_crm
from src.cnpj_finder import encontrar_cnpj_no_site
from src.enrichment import classificar_porte
from src.messages import gerar_mensagem_base
from src.exporter import export_leads_csv

logger = logging.getLogger(__name__)


def setup_logging() -> None:
    APP_LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
        handlers=[
            logging.FileHandler(APP_LOG_PATH, encoding="utf-8"),
            logging.StreamHandler(),
        ],
    )


def process_row(row: dict, crm_index: dict | None = None) -> dict:
    """Processa uma linha da license-list e retorna o lead qualificado."""
    name            = row.get("name")
    email           = row.get("email")
    product_id      = row.get("product_id")
    user_domain     = row.get("user_domain")
    raw_status      = row.get("status")
    entry_time      = row.get("entry_time")
    expiry_time     = row.get("expiry_time")
    support_end_time= row.get("support_end_time")

    # Domínio
    dominio_limpo = extrair_dominio(user_domain)
    if not dominio_valido(dominio_limpo):
        dominio_limpo = None

    # Site
    if dominio_limpo:
        site_result = verificar_site(dominio_limpo)
    else:
        site_result = {
            "site_ok": False, "status_code": None,
            "em_construcao": False, "titulo": "",
            "erro": "Sem domínio", "url_final": "",
        }

    # Classificação
    status_norm    = normalizar_status(raw_status)
    prospectar     = definir_prospectar(dominio_limpo, site_result["site_ok"], site_result["em_construcao"])
    tipo_prospeccao= definir_tipo_prospeccao(status_norm, prospectar)
    score          = calcular_score(dominio_limpo, site_result["site_ok"], site_result["em_construcao"], status_norm)

    # CRM
    telefone = ""
    tem_no_crm = ""
    status_contato = ""
    if crm_index:
        crm_match = encontrar_no_crm(email=email, dominio=dominio_limpo, nome=name, index=crm_index)
        if crm_match:
            tem_no_crm     = "Sim"
            telefone       = extrair_telefone_crm(crm_match)
            status_contato = definir_status_contato(prospectar, telefone_encontrado=bool(telefone))
        else:
            tem_no_crm     = "Não"
            status_contato = definir_status_contato(prospectar, telefone_encontrado=False)
    else:
        tem_no_crm     = ""
        status_contato = definir_status_contato(prospectar, telefone_encontrado=False)

    # CNPJ + Porte
    cnpj = ""
    porte = ""
    if dominio_limpo and site_result["site_ok"]:
        try:
            cnpj = encontrar_cnpj_no_site(dominio_limpo) or ""
        except Exception as e:
            logger.debug(f"Falha ao buscar CNPJ para {dominio_limpo}: {e}")
    if cnpj:
        try:
            porte = classificar_porte(cnpj)
        except Exception as e:
            logger.debug(f"Falha ao classificar porte para {cnpj}: {e}")

    # Motivo e observações
    motivo      = definir_motivo(dominio_limpo, site_result["site_ok"], site_result["em_construcao"], status_norm, prospectar)
    observacoes = gerar_observacoes(site_result, status_norm)

    # Mensagem base
    mensagem_base = gerar_mensagem_base(
        nome=name,
        dominio=dominio_limpo,
        tipo_prospeccao=tipo_prospeccao,
        status_licenca=status_norm,
        titulo_site=site_result["titulo"],
        motivo=motivo,
        porte=porte,
    )

    return {
        "CNPJ":               cnpj,
        "Nome":               name,
        "Telefone":           telefone,
        "Email":              email,
        "Porte":              porte,
        "Site":               dominio_limpo or "",
        "Número de Acesso":   "",
        "Prospectar":         prospectar,
        "Tipo de Prospecção": tipo_prospeccao,
        "Licença":            product_id,
        "Status Licença":     status_norm,
        "Score":              score,
        "Tem no CRM":         tem_no_crm,
        "Status Contato":     status_contato,
        "Motivo":             motivo,
        "Título do Site":     site_result["titulo"],
        "Site OK":            "Sim" if site_result["site_ok"] else "Não",
        "Site em Construção": "Sim" if site_result["em_construcao"] else "Não",
        "Data de Entrada":    entry_time,
        "Expira em":          expiry_time,
        "Fim do Suporte":     support_end_time,
        "Observações":        observacoes,
        "Mensagem Base":      mensagem_base,
    }


def main() -> None:
    setup_logging()
    logger.info("Iniciando processo V3 de qualificação e enriquecimento de leads.")

    try:
        df = load_license_csv()
    except Exception as e:
        logger.error(f"Processo interrompido ao carregar license-list: {e}")
        return

    try:
        linhas_originais = df.to_dict(orient="records")
    except Exception as e:
        logger.error(f"Erro ao converter DataFrame para registros: {e}")
        return

    # Carregar CRM (opcional — não trava sem ele)
    crm_index = None
    crm_path  = Path(CRM_CSV_PATH)
    if crm_path.exists():
        try:
            crm_index = carregar_e_indexar_crm(crm_path)
            logger.info("Base CRM carregada e indexada com sucesso.")
        except Exception as e:
            logger.warning(f"Não foi possível carregar o CRM ({e}). Continuando sem CRM.")
    else:
        logger.info("Arquivo CRM não encontrado. Pulando cruzamento com CRM.")

    records_out: list[dict] = []
    logger.info(f"Processando {len(linhas_originais)} leads...")

    for idx, row in enumerate(linhas_originais, start=1):
        try:
            linha_processada = process_row(row, crm_index=crm_index)
            records_out.append(linha_processada)
        except Exception as e:
            logger.warning(f"Erro ao processar lead na linha {idx}: {e}")
            continue

    if records_out:
        logger.info("Processamento concluído. Exportando...")
        output_path = export_leads_csv(records_out)
        logger.info(f"Arquivo exportado em: {output_path}")
        logger.info(f"Total de leads processados: {len(records_out)}")
    else:
        logger.warning("Nenhum dado foi gerado para exportação.")


if __name__ == "__main__":
    main()
