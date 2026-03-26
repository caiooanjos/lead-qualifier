"""
Configurações globais do projeto de qualificação de leads.
Contém caminhos de arquivos, mapeamento de colunas e constantes gerais.
"""
from pathlib import Path
from datetime import datetime


# ==========================================
# CAMINHOS E DIRETÓRIOS
# ==========================================
BASE_DIR = Path(__file__).resolve().parent

INPUT_DIR  = BASE_DIR / "data" / "input"
OUTPUT_DIR = BASE_DIR / "data" / "output"
LOGS_DIR   = BASE_DIR / "logs"

# Arquivos de entrada
# Para usar com dados reais: renomeie seu arquivo para esses nomes
LICENSE_LIST_PATH = INPUT_DIR / "mock_license_list.csv"
CRM_PATH          = INPUT_DIR / "mock_crm.csv"
CRM_CSV_PATH      = CRM_PATH  # alias usado no main.py

# Arquivo de saída — gera um novo com timestamp a cada execução
_timestamp        = datetime.now().strftime("%Y%m%d_%H%M")
LEADS_OUTPUT_PATH = OUTPUT_DIR / f"leads_qualificados_{_timestamp}.csv"

# Aliases de compatibilidade com código existente
LEADS_V1_PATH = LEADS_OUTPUT_PATH
LEADS_V2_PATH = LEADS_OUTPUT_PATH
LEADS_V3_PATH = LEADS_OUTPUT_PATH

# Logs
APP_LOG_PATH = LOGS_DIR / "app.log"


# ==========================================
# MAPEAMENTO E ESTRUTURAS DE DADOS
# ==========================================
LICENSE_COLUMNS = {
    "name":              "name",
    "email":             "email",
    "product_id":        "product_id",
    "product_base_name": "product_base_name",
    "license_id":        "license_id",
    "user_domain":       "user_domain",
    "status":            "status",
    "entry_time":        "entry_time",
    "expiry_time":       "expiry_time",
    "support_end_time":  "support_end_time",
}

LICENSE_REQUIRED_COLUMNS = list(LICENSE_COLUMNS.values())

# Colunas do CRM exportado
CRM_COL_EMAIL    = "Email"
CRM_COL_NOME     = "Nome"
CRM_COL_TELEFONE = "Telefone"

# Colunas finais da planilha de exportação
OUTPUT_COLUMNS = [
    "CNPJ",
    "Nome",
    "Telefone",
    "Email",
    "Porte",
    "Site",
    "Número de Acesso",
    "Prospectar",
    "Tipo de Prospecção",
    "Licença",
    "Status Licença",
    "Score",
    "Tem no CRM",
    "Status Contato",
    "Motivo",
    "Título do Site",
    "Site OK",
    "Site em Construção",
    "Data de Entrada",
    "Expira em",
    "Fim do Suporte",
    "Observações",
    "Mensagem Base",
]


# ==========================================
# SCRAPING / VALIDAÇÕES
# ==========================================
CONSTRUCTION_KEYWORDS = [
    "em construção",
    "under construction",
    "coming soon",
    "breve",
    "em manutenção",
    "manutenção",
]

REQUEST_TIMEOUT  = 10
USER_AGENT       = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/120.0.0.0 Safari/537.36"
)
DEFAULT_ENCODING = "utf-8-sig"
VALID_STATUS     = {"free", "active", "inactive"}