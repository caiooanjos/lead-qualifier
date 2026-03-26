# 🎯 Lead Qualifier — Pipeline de Qualificação Automática de Leads

> Ferramenta Python que automatiza a qualificação e scoring de leads
> a partir do cruzamento de listas de licenças com dados de CRM.

---

## 🔍 O Problema

O processo manual de qualificação de leads envolvia verificar, lead a lead:

- Se o cliente possuía um domínio cadastrado
- Se o site estava no ar ou em manutenção
- Qual produto havia adquirido e se a licença estava ativa
- Se o lead existia na base do CRM e se havia telefone para contato

Com centenas de leads, esse processo levava horas e era suscetível a erros humanos.

---

## ⚙️ A Solução

Um pipeline Python modular que, a partir de dois arquivos CSV, executa automaticamente:

1. **Carregamento** dos dados com suporte a múltiplos encodings e separadores
2. **Verificação de domínio** — valida e limpa o domínio de cada lead
3. **Verificação de site** — checa se o site está no ar e se está em manutenção
4. **Cruzamento com CRM** — busca o lead por e-mail, domínio ou nome e extrai o telefone
5. **Scoring** — atribui pontuação com base nos critérios abaixo
6. **Classificação** — categoriza o lead e define o tipo de prospecção
7. **Exportação** — gera planilha final pronta para uso comercial

---

## 📊 Lógica de Scoring

| Critério                        | Pontos |
|---------------------------------|--------|
| Possui domínio cadastrado       | +20    |
| Site está no ar                 | +30    |
| Site funcional (não manutenção) | +20    |
| Licença ativa                   | +20    |
| Telefone encontrado no CRM      | +10    |

---

## 🗂️ Categorias de Saída

| Categoria                 | Descrição                                         |
|---------------------------|---------------------------------------------------|
| ✅ Pronto para prospectar | Site OK + licença ativa + telefone no CRM         |
| 📞 Buscar telefone        | Site OK + licença ativa, mas sem telefone no CRM  |
| 🔧 Site em manutenção     | Domínio existe mas site está em construção        |
| ❌ Site fora do ar        | Domínio existe mas site não responde              |
| 🌐 Sem domínio            | Nenhum domínio cadastrado na licença              |

---

## 🏗️ Arquitetura do Projeto
lead-qualifier/
│
├── data/
│ ├── input/
│ │ ├── mock_license_list.csv ← entrada de exemplo (dados fictícios)
│ │ └── mock_crm.csv ← entrada de exemplo (dados fictícios)
│ └── output/ ← gerado automaticamente ao rodar
│
├── src/
│ ├── loader.py # Carregamento robusto do CSV (multi-encoding)
│ ├── domain_utils.py # Extração e validação de domínios
│ ├── site_checker.py # Verificação de status do site
│ ├── crm_matcher.py # Cruzamento com base do CRM
│ ├── classifier.py # Scoring e classificação dos leads
│ ├── cnpj_finder.py # Busca de CNPJ no site do lead
│ ├── enrichment.py # Classificação de porte da empresa
│ ├── messages.py # Geração de mensagem base personalizada
│ └── exporter.py # Exportação da planilha final
│
├── config.py # Caminhos, colunas e constantes globais
├── main.py # Orquestrador principal
├── requirements.txt
└── README.md

text

---

## 🚀 Como Usar

**1. Clone o repositório**
```bash
git clone https://github.com/seu-usuario/lead-qualifier.git
cd lead-qualifier
```

**2. Crie e ative o ambiente virtual**
```bash
python -m venv .venv
source .venv/bin/activate      # Linux/Mac
.venv\Scripts\activate         # Windows
```

**3. Instale as dependências**
```bash
pip install -r requirements.txt
```

**4. Configure os arquivos de entrada**

Coloque seus arquivos em `data/input/` com os nomes:
- `mock_license_list.csv` — lista de licenças exportada do sistema
- `mock_crm.csv` — exportação do CRM

> Para usar outros nomes, edite apenas o `config.py`.

**5. Execute**
```bash
python main.py
```

O resultado será gerado em `data/output/leads_qualificados_YYYYMMDD_HHMM.csv`.

---

## 🛠️ Tecnologias

| Biblioteca | Uso                                       |
|------------|-------------------------------------------|
| `pandas`   | Leitura, cruzamento e exportação de CSV   |
| `requests` | Verificação HTTP dos sites                |
| `pathlib`  | Gerenciamento de caminhos multiplataforma |
| `logging`  | Logs estruturados de execução             |

---

## 📁 Dados de Exemplo

Os arquivos em `data/input/` são **completamente fictícios**, gerados com a biblioteca
[Faker](https://faker.readthedocs.io/) para fins de demonstração.
Nenhum dado real de clientes está presente neste repositório.

---

## 👤 Autor

**Caio Anjos** — [LinkedIn](https://www.linkedin.com/in/caiooanjo/) · [Portfólio](https://caioanjos.online/)