import streamlit as st
import pandas as pd
import re
import os
import time
import base64
import random
from datetime import datetime

# --- Arquivos de Identidade Visual ---
ARQUIVO_FAVICON = "favicon_equatorial.png"
ARQUIVO_LOGO = "logo_equatorial.png"
ARQUIVO_PARQUET = "base_mapeamento.parquet"
ARQUIVO_CSV = "base_mapeamento.csv"

# --- Configuração da Página ---
st.set_page_config(
    page_title="Rateio Fácil – Grupo Equatorial | GD Goiás",
    page_icon=ARQUIVO_FAVICON if os.path.exists(ARQUIVO_FAVICON) else "⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- CSS Customizado (Identidade Grupo Equatorial - "Nosso Jeito") ---
st.markdown(
    """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

        html, body, [class*="css"] {
            font-family: 'Inter', 'Segoe UI', sans-serif;
        }

        .block-container {
            padding-top: 1.8rem;
            padding-bottom: 2.5rem;
            max-width: 1120px;
        }

        /* Animação de respiração verde claro */
        @keyframes respiracaoVerde {
            0%, 100% {
                opacity: 1;
                text-shadow: 0 0 6px rgba(134, 239, 172, 0.55), 0 0 14px rgba(74, 222, 128, 0.35);
            }
            50% {
                opacity: 0.6;
                text-shadow: 0 0 2px rgba(134, 239, 172, 0.2), 0 0 6px rgba(74, 222, 128, 0.15);
            }
        }

        @keyframes pulsoBolinha {
            0%, 100% {
                transform: scale(1);
                box-shadow: 0 0 0 0 rgba(134, 239, 172, 0.7), 0 0 10px rgba(74, 222, 128, 0.8);
            }
            50% {
                transform: scale(0.92);
                box-shadow: 0 0 0 6px rgba(134, 239, 172, 0), 0 0 4px rgba(74, 222, 128, 0.3);
            }
        }

        /* Sidebar Azul Royal Equatorial */
        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, #162E99 0%, #0E1F6B 55%, #091547 100%);
            border-right: 1px solid rgba(0, 229, 255, 0.22);
        }
        section[data-testid="stSidebar"] * {
            color: #EAF2FF;
        }

        /* Logo oficial Grupo Equatorial na sidebar */
        .eqtl-brand {
            margin-bottom: 16px;
        }
        .eqtl-brand-img {
            width: 100%;
            max-width: 195px;
            height: auto;
            display: block;
            margin-bottom: 8px;
            mix-blend-mode: screen;
        }
        .eqtl-brand-top {
            font-size: 0.68rem;
            font-weight: 700;
            letter-spacing: 0.18em;
            color: #BFD7FF;
            text-transform: uppercase;
        }
        .eqtl-brand-name {
            font-size: 1.55rem;
            font-weight: 800;
            color: #FFFFFF;
            letter-spacing: -0.02em;
            line-height: 1.1;
            margin-top: 2px;
        }
        .eqtl-brand-sub {
            font-size: 0.85rem;
            font-weight: 600;
            color: #00E5FF;
            margin-top: 4px;
        }

        /* Card de status na sidebar */
        .sidebar-status {
            background: rgba(255, 255, 255, 0.08);
            border: 1px solid rgba(134, 239, 172, 0.35);
            border-radius: 16px;
            padding: 15px 16px;
            margin: 14px 0;
            backdrop-filter: blur(6px);
        }
        .sidebar-status-label {
            display: flex;
            align-items: center;
            gap: 8px;
            font-size: 0.72rem;
            font-weight: 700;
            letter-spacing: 0.09em;
            color: #86EFAC;
            margin-bottom: 8px;
            animation: respiracaoVerde 2.6s ease-in-out infinite;
        }
        .status-dot {
            display: inline-block;
            width: 9px;
            height: 9px;
            border-radius: 50%;
            background: #86EFAC;
            animation: pulsoBolinha 2.6s ease-in-out infinite;
        }
        .sidebar-status-value {
            font-size: 1.5rem;
            font-weight: 800;
            color: #86EFAC;
            margin: 0;
            animation: respiracaoVerde 2.6s ease-in-out infinite;
        }
        .sidebar-status-sub {
            font-size: 0.78rem;
            color: #C7DAFA;
            margin-top: 4px;
            line-height: 1.4;
        }

        /* Card de mensagem de incentivo na sidebar */
        .sidebar-incentivo {
            background: rgba(0, 229, 255, 0.08);
            border-left: 3px solid #00E5FF;
            border-radius: 0 12px 12px 0;
            padding: 12px 14px;
            margin-top: 14px;
            font-size: 0.82rem;
            color: #EAF2FF;
            line-height: 1.5;
            font-style: italic;
        }
        .sidebar-incentivo-titulo {
            font-style: normal;
            font-size: 0.68rem;
            font-weight: 700;
            letter-spacing: 0.1em;
            color: #7CE8FF;
            text-transform: uppercase;
            margin-bottom: 5px;
        }

        /* Pequeno rodapé comemorativo */
        .sidebar-data-especial {
            margin-top: 8px;
            font-size: 0.78rem;
            color: #FDE68A;
            font-weight: 600;
            line-height: 1.4;
        }

        /* Cabeçalho Hero inspirado no "Nosso Jeito" */
        .hero-card {
            position: relative;
            overflow: hidden;
            background: linear-gradient(135deg, #1B38B2 0%, #122782 65%, #0C1A59 100%);
            padding: 1.85rem 2.2rem;
            border-radius: 22px;
            color: white;
            margin-bottom: 1.5rem;
            box-shadow: 0 12px 30px rgba(18, 39, 130, 0.28);
        }
        .hero-orb-gold {
            position: absolute;
            width: 140px;
            height: 140px;
            border-radius: 50%;
            background: radial-gradient(circle at 30% 30%, #F7D469 0%, #B89332 100%);
            opacity: 0.28;
            bottom: -65px;
            left: -40px;
        }
        .hero-pill-green {
            position: absolute;
            width: 34px;
            height: 110px;
            border-radius: 999px;
            background: linear-gradient(180deg, #35D399 0%, #128C7E 100%);
            right: 52px;
            bottom: -24px;
        }
        .hero-pill-green::after {
            content: "";
            position: absolute;
            width: 14px;
            height: 14px;
            border-radius: 50%;
            background: #FFFFFF;
            top: 10px;
            left: 10px;
        }
        .hero-pill-blue {
            position: absolute;
            width: 28px;
            height: 76px;
            border-radius: 999px;
            background: linear-gradient(180deg, #4DA6FF 0%, #1E4FBF 100%);
            right: 16px;
            bottom: -24px;
        }
        .hero-pill-blue::after {
            content: "";
            position: absolute;
            width: 12px;
            height: 12px;
            border-radius: 50%;
            background: #FFFFFF;
            top: 8px;
            left: 8px;
        }
        .hero-badge {
            position: relative;
            z-index: 2;
            display: inline-block;
            background: rgba(0, 229, 255, 0.16);
            border: 1px solid rgba(0, 229, 255, 0.45);
            color: #7CE8FF;
            padding: 4px 14px;
            border-radius: 999px;
            font-size: 0.72rem;
            font-weight: 700;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            margin-bottom: 0.65rem;
        }
        .hero-title {
            position: relative;
            z-index: 2;
            font-size: 2rem;
            font-weight: 800;
            margin: 0;
            line-height: 1.15;
            background: linear-gradient(90deg, #FFFFFF 0%, #7CE8FF 55%, #00E5FF 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        .hero-subtitle {
            position: relative;
            z-index: 2;
            color: #D7E5FF;
            font-size: 0.96rem;
            margin-top: 0.45rem;
            margin-bottom: 0;
            max-width: 78%;
        }

        /* Caixa de texto */
        textarea {
            font-family: 'Consolas', 'Fira Code', monospace !important;
            font-size: 0.95rem !important;
            border-radius: 14px !important;
            border: 1.5px solid rgba(27, 56, 178, 0.25) !important;
            padding: 14px !important;
        }
        textarea:focus {
            border-color: #00B8D9 !important;
            box-shadow: 0 0 0 3px rgba(0, 229, 255, 0.2) !important;
        }

        /* Botão principal */
        div[data-testid="stFormSubmitButton"] > button,
        div[data-testid="stButton"] > button[kind="primary"] {
            background: linear-gradient(90deg, #00C6FF 0%, #2EC59B 100%) !important;
            color: #091547 !important;
            border: none !important;
            border-radius: 999px !important;
            font-weight: 700 !important;
            font-size: 0.96rem !important;
            padding: 0.65rem 1.4rem !important;
            box-shadow: 0 6px 18px rgba(0, 198, 255, 0.28) !important;
            transition: all 0.2s ease !important;
        }
        div[data-testid="stFormSubmitButton"] > button:hover,
        div[data-testid="stButton"] > button[kind="primary"]:hover {
            transform: translateY(-1px);
            box-shadow: 0 8px 22px rgba(46, 197, 155, 0.4) !important;
        }

        /* Botões de download */
        div[data-testid="stDownloadButton"] > button {
            border-radius: 999px !important;
            font-weight: 600 !important;
            border: 1.5px solid rgba(27, 56, 178, 0.28) !important;
            padding: 0.6rem 1.2rem !important;
            transition: all 0.2s ease !important;
        }
        div[data-testid="stDownloadButton"] > button:hover {
            border-color: #00B8D9 !important;
            transform: translateY(-1px);
        }

        /* Cards de métricas */
        div[data-testid="stMetric"] {
            background: rgba(27, 56, 178, 0.05);
            border: 1px solid rgba(27, 56, 178, 0.16);
            border-top: 3px solid #00C6FF;
            border-radius: 14px;
            padding: 14px 18px;
        }

        /* Abas estilizadas */
        button[data-baseweb="tab"] {
            font-weight: 600 !important;
            border-radius: 999px !important;
            padding: 6px 16px !important;
        }

        footer {visibility: hidden;}
        #MainMenu {visibility: hidden;}
        header[data-testid="stHeader"] {background: transparent;}
    </style>
    """,
    unsafe_allow_html=True,
)

# --- Pré-compilação de Regex ---
PADRAO_NAO_DIGITOS = re.compile(r"\D")
PADRAO_ESPACOS = re.compile(r"\s+")
PADRAO_PERCENTUAL = re.compile(r"^\d{1,3}([.,]\d+)?%?$")

MENSAGENS_INCENTIVO = [
    "Nosso jeito é ter atitude para transformar o futuro. Ótimo trabalho hoje!",
    "Cada UC validada com cuidado faz toda a diferença no resultado do time.",
    "Foco no que importa, agilidade no processo e excelência na entrega!",
    "Grandes resultados nascem da dedicação nos detalhes de todos os dias.",
    "Você está fazendo a diferença. Seguimos juntos, com energia e propósito!",
    "Menos retrabalho, mais inteligência e tempo livre para o que importa.",
]

# --- Piadas Internas de GD (exibidas em "baralho", sem repetir até acabar todas) ---
MENSAGENS_SPINNER = [
    "Vendo se esse rateio fecha em 100% ou em 99,99% por culpa do Excel...",
    "Torcendo para não aparecer uma UC de 2012 perdida no meio da lista...",
    "Calculando se o excedente sobra ou se vira lenda urbana...",
    "Procurando o 0,01% que sumiu misteriosamente...",
    "Traduzindo UC antiga pra ANEEL antes que alguém abra chamado...",
    "Conferindo se o titular não mandou o rateio da usina errada...",
    "Checando se tem UC duplicada escondida no meio de 200 linhas...",
    "Consultando a base ANEEL — sem depender de 'achei que tava ativo'...",
    "Lendo planilha de cliente com a fé em dia...",
    "Verificando se o sol gerou mais que a criatividade da planilha...",
    "Passando o pente fino pra não sobrar crédito órfão...",
    "Preparando o CSV bonito pra não dar dor de cabeça na importação...",
    "Perguntando pra base se essa UC existe mesmo ou é só impressão...",
    "Desviando de vírgula de milhar e traço fantasma...",
    "Ajeitando os 15 dígitos com todo carinho...",
]


def proxima_mensagem_spinner() -> str:
    """
    Entrega uma piada de GD diferente a cada clique.
    Só embaralha de novo depois que todas as frases já tiverem aparecido.
    """
    if "fila_spinner" not in st.session_state or not st.session_state.fila_spinner:
        baralho = MENSAGENS_SPINNER.copy()
        random.shuffle(baralho)
        st.session_state.fila_spinner = baralho
    return st.session_state.fila_spinner.pop()


def obter_mensagem_data_especial(agora: datetime):
    dia, mes, ano = agora.day, agora.month, agora.year
    if (dia, mes) in [(24, 12), (25, 12)]:
        return "🎄 Boas festas! Feliz Natal, time GD!", "neve"
    if (dia, mes) in [(31, 12), (1, 1)]:
        return f"🎆 Feliz {ano if dia == 1 else ano + 1}! Menos UC inativa neste ano!", "baloes"
    if (dia, mes) == (9, 11):
        return "🎂 Dia especial! Parabéns, Naelsen!", "baloes"
    return None, None


def carregar_imagem_base64(caminho: str):
    if os.path.exists(caminho):
        with open(caminho, "rb") as f:
            return base64.b64encode(f.read()).decode("utf-8")
    return None


def _normalizar_nome_coluna(nome: str) -> str:
    return re.sub(r"[^A-Z0-9]", "", str(nome).upper())


@st.cache_resource(show_spinner="Carregando base de mapeamento...")
def carregar_base_mapeamento():
    """
    Carrega apenas as 2 colunas necessárias (NUM_UC_ANEEL e NUM_UC_ANTIGA)
    em formato int64 compacto, sem criar dict/set gigantes na RAM.
    """
    caminho = None
    tipo = None

    if os.path.exists(ARQUIVO_PARQUET):
        caminho = ARQUIVO_PARQUET
        tipo = "parquet"
    elif os.path.exists(ARQUIVO_CSV):
        caminho = ARQUIVO_CSV
        tipo = "csv"
    else:
        return None, None, "Nenhum arquivo de base encontrado (base_mapeamento.parquet ou base_mapeamento.csv)."

    try:
        if tipo == "parquet":
            import pyarrow.parquet as pq
            colunas_arquivo = pq.read_schema(caminho).names
        else:
            colunas_arquivo = list(pd.read_csv(caminho, sep=";", nrows=0, encoding="utf-8-sig").columns)

        colunas_norm = {_normalizar_nome_coluna(c): c for c in colunas_arquivo}
        col_antiga = None
        col_nova = None

        for norm, original in colunas_norm.items():
            if "UCANTIGA" in norm or "NUMUCANTIGA" in norm:
                col_antiga = original
            if "UCANEEL" in norm or "NUMUCANEEL" in norm:
                col_nova = original

        if col_antiga is None or col_nova is None:
            if len(colunas_arquivo) >= 4:
                col_nova = colunas_arquivo[1]
                col_antiga = colunas_arquivo[2]
            elif len(colunas_arquivo) >= 2:
                col_antiga = colunas_arquivo[0]
                col_nova = colunas_arquivo[1]
            else:
                return None, None, "A base não possui colunas suficientes."

        if tipo == "parquet":
            df = pd.read_parquet(caminho, columns=[col_nova, col_antiga])
        else:
            df = pd.read_csv(caminho, sep=";", usecols=[col_nova, col_antiga], dtype=str, encoding="utf-8-sig")

        def _limpar_para_int(serie):
            if pd.api.types.is_integer_dtype(serie):
                return serie.astype("int64")
            return pd.to_numeric(
                serie.fillna("")
                .astype(str)
                .str.replace(r"\.0+$", "", regex=True)
                .str.replace(r"\D", "", regex=True),
                errors="coerce",
            )

        s_nova = _limpar_para_int(df[col_nova])
        s_antiga = _limpar_para_int(df[col_antiga])
        del df

        mask_nova = s_nova.notna()
        df_base = pd.DataFrame({
            "nova": s_nova[mask_nova].astype("int64"),
            "antiga": s_antiga[mask_nova].fillna(-1).astype("int64"),
        })
        del s_nova, s_antiga

        total_ucs = int(df_base["nova"].nunique())
        return df_base, total_ucs, None

    except Exception as e:
        return None, None, f"Erro ao ler a base: {e}"


def extrair_formulario_excel(arquivo_upload):
    """
    Lê o 'Formulário de Solicitação de Rateio Equatorial' (.xlsx / .xls)
    respeitando o FORMATO REAL da célula no Excel:
      - Célula numérica formatada com '%' (ex.: 0.00%): multiplica por 100 (0.0124 -> 1,24)
      - Célula numérica SEM '%' no formato (General / 0.00): mantém o valor literal (0.05 -> 0,05)
      - Célula texto (ex.: '4,5%' ou '0%'): remove '%' e mantém o valor literal
    Retorna (texto_extraido, linhas_excel) preservando o número real de cada linha no Excel.
    """
    nome_arq = getattr(arquivo_upload, "name", "").lower()
    eh_xls = nome_arq.endswith(".xls")
    arquivo_upload.seek(0)

    linhas_extraidas = []
    linhas_excel = []

    if eh_xls:
        import xlrd

        wb = xlrd.open_workbook(file_contents=arquivo_upload.read(), formatting_info=True)
        ws = wb.sheet_by_name("Lista de Rateio") if "Lista de Rateio" in wb.sheet_names() else wb.sheet_by_index(0)

        linha_cabecalho = None
        col_uc = None
        col_pct = None

        limite_busca = min(30, ws.nrows)
        for i in range(limite_busca):
            for j in range(ws.ncols):
                val = ws.cell_value(i, j)
                if val is None or str(val).strip() == "":
                    continue
                txt = str(val).strip().lower()
                if txt == "unidade consumidora":
                    linha_cabecalho = i
                    col_uc = j
                elif linha_cabecalho == i and ("excedente" in txt or "%" in txt or "percent" in txt):
                    col_pct = j
            if linha_cabecalho is not None and col_uc is not None and col_pct is not None:
                break

        if linha_cabecalho is None:
            linha_cabecalho, col_uc, col_pct = 9, 2, 4
        elif col_pct is None:
            col_pct = col_uc + 2 if (col_uc + 2) < ws.ncols else (col_uc + 1)

        for i in range(linha_cabecalho + 1, ws.nrows):
            if col_uc >= ws.ncols:
                break
            uc_val = ws.cell_value(i, col_uc)
            if uc_val is None or str(uc_val).strip() == "":
                continue

            uc_limpa = PADRAO_NAO_DIGITOS.sub("", str(uc_val).strip())
            if not uc_limpa:
                continue

            pct_float = 0.0
            if col_pct < ws.ncols:
                c_type = ws.cell_type(i, col_pct)
                c_val = ws.cell_value(i, col_pct)

                if c_type == xlrd.XL_CELL_NUMBER:
                    xf = wb.xf_list[ws.cell_xf_index(i, col_pct)]
                    fmt = wb.format_map[xf.format_key].format_str or ""
                    pct_float = float(c_val) * 100.0 if "%" in fmt else float(c_val)
                elif c_val is not None and str(c_val).strip() != "":
                    pct_s = str(c_val).strip().replace("%", "").replace(",", ".")
                    try:
                        pct_float = float(pct_s)
                    except ValueError:
                        pct_float = 0.0

            linhas_extraidas.append(f"{uc_limpa} {pct_float:.2f}".replace(".", ","))
            linhas_excel.append(i + 1)
    else:
        import openpyxl

        wb = openpyxl.load_workbook(arquivo_upload, data_only=True, read_only=True)
        ws = wb["Lista de Rateio"] if "Lista de Rateio" in wb.sheetnames else wb.worksheets[0]

        linha_cabecalho = None
        col_uc = None
        col_pct = None

        for i, row in enumerate(ws.iter_rows(min_row=1, max_row=30)):
            for j, cell in enumerate(row):
                val = cell.value
                if val is None or str(val).strip() == "":
                    continue
                txt = str(val).strip().lower()
                if txt == "unidade consumidora":
                    linha_cabecalho = i + 1  # base 1
                    col_uc = j
                elif linha_cabecalho == (i + 1) and ("excedente" in txt or "%" in txt or "percent" in txt):
                    col_pct = j
            if linha_cabecalho is not None and col_uc is not None and col_pct is not None:
                break

        if linha_cabecalho is None:
            linha_cabecalho, col_uc, col_pct = 10, 2, 4
        elif col_pct is None:
            col_pct = col_uc + 2

        linhas_vazias_seguidas = 0
        for r_idx, row in enumerate(ws.iter_rows(min_row=linha_cabecalho + 1), start=linha_cabecalho + 1):
            if col_uc >= len(row):
                break
            uc_val = row[col_uc].value
            if uc_val is None or str(uc_val).strip() == "":
                linhas_vazias_seguidas += 1
                # Evita percorrer 1 milhão de linhas vazias no modelo oficial
                if linhas_vazias_seguidas >= 200:
                    break
                continue
            linhas_vazias_seguidas = 0

            uc_limpa = PADRAO_NAO_DIGITOS.sub("", str(uc_val).strip())
            if not uc_limpa:
                continue

            pct_float = 0.0
            if col_pct < len(row):
                pct_cell = row[col_pct]
                c_val = pct_cell.value
                if isinstance(c_val, (int, float)) and not isinstance(c_val, bool):
                    fmt = str(pct_cell.number_format or "")
                    pct_float = float(c_val) * 100.0 if "%" in fmt else float(c_val)
                elif c_val is not None and str(c_val).strip() != "":
                    pct_s = str(c_val).strip().replace("%", "").replace(",", ".")
                    try:
                        pct_float = float(pct_s)
                    except ValueError:
                        pct_float = 0.0

            linhas_extraidas.append(f"{uc_limpa} {pct_float:.2f}".replace(".", ","))
            linhas_excel.append(r_idx)

        wb.close()

    return "\n".join(linhas_extraidas), linhas_excel


def processar_texto(conteudo: str, df_base: pd.DataFrame, linhas_origem=None):
    linhas = conteudo.split("\n")
    itens_parsed = []
    relatorio_erros = []

    nao_digitos_sub = PADRAO_NAO_DIGITOS.sub
    espacos_split = PADRAO_ESPACOS.split
    pct_match = PADRAO_PERCENTUAL.match

    for pos, linha in enumerate(linhas):
        idx = (
            linhas_origem[pos]
            if (linhas_origem is not None and pos < len(linhas_origem))
            else (pos + 1)
        )
        linha_limpa = linha.strip()
        if not linha_limpa:
            continue

        partes = espacos_split(linha_limpa)
        uc_crua = None
        percentual_float = 0.0
        uc_encontrada = False

        for parte in partes[:2]:
            # Se casa com formato de percentual (ex.: 4,00 | 1.5 | 50 | 100%), é percentual.
            # Qualquer valor com vírgulas de milhar ou hífen (ex.: 1,394,898,012-44) é tratado como UC.
            if pct_match(parte):
                try:
                    valor = float(parte.replace("%", "").replace(",", "."))
                    if valor <= 100.0:
                        percentual_float = valor
                        continue
                except ValueError:
                    pass

            candidato_uc = nao_digitos_sub("", parte)
            if candidato_uc:
                uc_crua = candidato_uc
                uc_encontrada = True

        if not uc_encontrada and list(filter(None, partes)):
            relatorio_erros.append(
                {
                    "Linha": idx,
                    "Conteúdo Original": linha_limpa,
                    "Motivo": "Não foi possível identificar uma UC nesta linha.",
                }
            )
            continue

        if uc_crua:
            itens_parsed.append((idx, linha_limpa, uc_crua, int(uc_crua), percentual_float))

    ucs_consulta = {item[3] for item in itens_parsed}
    mapa_antiga_local = {}
    novas_validas_local = set()

    if ucs_consulta:
        df_match_antiga = df_base[df_base["antiga"].isin(ucs_consulta)]
        mapa_antiga_local = dict(zip(df_match_antiga["antiga"], df_match_antiga["nova"]))

        df_match_nova = df_base[df_base["nova"].isin(ucs_consulta)]
        novas_validas_local = set(df_match_nova["nova"].tolist())

    dados_processados = []
    soma_percentuais = 0.0
    houve_percentual = False
    ucs_vistas = {}  # Guarda {uc_final_15_digitos: primeira_linha}

    for idx, linha_limpa, uc_crua, uc_num, percentual_float in itens_parsed:
        if uc_num in mapa_antiga_local:
            uc_final = str(mapa_antiga_local[uc_num]).zfill(15)
        elif uc_num in novas_validas_local:
            uc_final = uc_crua.zfill(15)
        else:
            relatorio_erros.append(
                {
                    "Linha": idx,
                    "Conteúdo Original": linha_limpa,
                    "Motivo": "UC INATIVA ou ERRADA (não consta como UC Antiga nem UC ANEEL na base).",
                }
            )
            continue

        # Verificação de UC duplicada (já após converter antiga -> nova)
        if uc_final in ucs_vistas:
            linha_orig = ucs_vistas[uc_final]
            relatorio_erros.append(
                {
                    "Linha": idx,
                    "Conteúdo Original": linha_limpa,
                    "Motivo": f"UC DUPLICADA (mesma UC ANEEL {uc_final} já apareceu na linha {linha_orig}).",
                }
            )
            continue
        ucs_vistas[uc_final] = idx

        percentual_str = f"{percentual_float:.2f}".replace(".", ",")
        dados_processados.append((uc_final, percentual_str))
        soma_percentuais += percentual_float
        if percentual_float > 0:
            houve_percentual = True

    relatorio_erros.sort(key=lambda x: x["Linha"])
    return dados_processados, relatorio_erros, soma_percentuais, houve_percentual


# --- Carregamento da Base e Logo ---
df_base, total_ucs, erro_base = carregar_base_mapeamento()
logo_b64 = carregar_imagem_base64(ARQUIVO_LOGO)

# --- Estado Persistente ---
if "texto_entrada" not in st.session_state:
    st.session_state.texto_entrada = ""
if "resultado_validacao" not in st.session_state:
    st.session_state.resultado_validacao = None
if "mensagem_incentivo" not in st.session_state:
    st.session_state.mensagem_incentivo = random.choice(MENSAGENS_INCENTIVO)
if "contador_sucessos_data" not in st.session_state:
    st.session_state.contador_sucessos_data = 0


def limpar_tudo():
    st.session_state.texto_entrada = ""
    st.session_state.resultado_validacao = None


# --- Data e Easter Egg Comemorativo ---
agora = datetime.now()
msg_data_especial, efeito_data = obter_mensagem_data_especial(agora)

# --- Barra Lateral ---
with st.sidebar:
    if logo_b64:
        st.markdown(
            f"""
            <div class="eqtl-brand">
                <img class="eqtl-brand-img" src="data:image/png;base64,{logo_b64}" alt="Grupo Equatorial">
                <div class="eqtl-brand-sub">⚡ GD Goiás • Rateio Fácil</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            """
            <div class="eqtl-brand">
                <div class="eqtl-brand-top">GRUPO</div>
                <div class="eqtl-brand-name">equatorial</div>
                <div class="eqtl-brand-sub">⚡ GD Goiás • Rateio Fácil</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    if erro_base:
        st.error(erro_base)
    else:
        total_fmt = f"{total_ucs:,}".replace(",", ".")
        st.markdown(
            f"""
            <div class="sidebar-status">
                <div class="sidebar-status-label">
                    <span class="status-dot"></span> BASE ATIVA
                </div>
                <div class="sidebar-status-value">{total_fmt}</div>
                <div class="sidebar-status-sub">UCs ANEEL carregadas</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown(
        f"""
        <div class="sidebar-incentivo">
            <div class="sidebar-incentivo-titulo">✨ Mensagem do dia</div>
            “{st.session_state.mensagem_incentivo}”
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.divider()
    if agora.weekday() == 4 and agora.hour >= 8:
        st.markdown(
            "<div style='color:#FF85C0; font-weight:700; font-size:0.85rem;'>Sexta Feita, 8:00... quem fez... fez...</div>",
            unsafe_allow_html=True,
        )
    else:
        st.caption(f"Criado, idealizado e executado por Naelsen Pinho do Nascimento • {agora.year}")

    if msg_data_especial:
        st.markdown(
            f"<div class='sidebar-data-especial'>{msg_data_especial}</div>",
            unsafe_allow_html=True,
        )

# --- Cabeçalho Hero ---
st.markdown(
    """
    <div class="hero-card">
        <div class="hero-orb-gold"></div>
        <div class="hero-pill-green"></div>
        <div class="hero-pill-blue"></div>
        <div class="hero-badge">Nosso Jeito • GD Goiás</div>
        <h1 class="hero-title">Rateio Fácil</h1>
        <p class="hero-subtitle">Envie o formulário de solicitação ou cole a lista de UCs para validar na base ANEEL e gerar os arquivos CSV e TXT prontos em segundos.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

if erro_base:
    st.stop()

# --- Abas de Entrada ---
aba_colar, aba_arquivo = st.tabs(["📝 Colar Lista", "📂 Enviar Formulário - Padrão Equatorial"])

conteudo_para_processar = None
linhas_origem = None
origem_label = "Lista Colada"
disparou_validacao = False
msg_spinner_atual = None

with aba_colar:
    with st.form("form_colar", clear_on_submit=False):
        texto = st.text_area(
            "Cole as UCs e percentuais (um registro por linha):",
            value=st.session_state.texto_entrada,
            height=260,
            placeholder="Exemplo:\n12345678 50,00\n98765432 50,00",
        )
        c_sub1, c_sub2 = st.columns([3, 1])
        with c_sub1:
            enviar_colar = st.form_submit_button("✔ Validar e gerar arquivos", use_container_width=True)
        with c_sub2:
            limpar_colar = st.form_submit_button("🗑 Limpar", use_container_width=True)

        if limpar_colar:
            limpar_tudo()
            st.rerun()
        elif enviar_colar:
            st.session_state.texto_entrada = texto
            conteudo_para_processar = texto
            linhas_origem = None
            origem_label = "Lista Colada"
            disparou_validacao = True
            msg_spinner_atual = proxima_mensagem_spinner()

with aba_arquivo:
    st.info("ℹ️ Este modo está em fase de testes — confira os dados gerados antes de enviar ao sistema.", icon="🧪")
    arquivo_upload = st.file_uploader(
        "Anexe o Formulário de Solicitação de Rateio (.xlsx, .xls) ou arquivo .csv / .txt:",
        type=["xlsx", "xls", "csv", "txt"],
    )
    if arquivo_upload is not None:
        if st.button("✔ Ler formulário, validar e gerar arquivos", type="primary", use_container_width=True):
            nome_arq = arquivo_upload.name.lower()
            msg_spinner_atual = proxima_mensagem_spinner()
            try:
                with st.spinner(msg_spinner_atual):
                    if nome_arq.endswith((".xlsx", ".xls")):
                        conteudo_para_processar, linhas_origem = extrair_formulario_excel(arquivo_upload)
                        origem_label = "Excel"
                    else:
                        try:
                            conteudo_para_processar = arquivo_upload.read().decode("utf-8-sig")
                        except UnicodeDecodeError:
                            arquivo_upload.seek(0)
                            conteudo_para_processar = arquivo_upload.read().decode("latin-1")
                        conteudo_para_processar = conteudo_para_processar.replace(";", " ")
                        linhas_origem = None
                        origem_label = "Arquivo"
                disparou_validacao = True
            except Exception as e:
                st.error(f"Não foi possível ler o arquivo enviado: {e}")

# --- Processamento ---
if disparou_validacao:
    if not conteudo_para_processar or not conteudo_para_processar.strip():
        st.session_state.resultado_validacao = None
        st.warning("Nenhuma Unidade Consumidora válida foi encontrada na entrada.")
    else:
        with st.spinner(msg_spinner_atual or proxima_mensagem_spinner()):
            t0 = time.perf_counter()
            dados, erros, soma_pct, houve_pct = processar_texto(
                conteudo_para_processar, df_base, linhas_origem=linhas_origem
            )
            tempo_exec = time.perf_counter() - t0

        st.session_state.resultado_validacao = {
            "dados": dados,
            "erros": erros,
            "soma_pct": soma_pct,
            "houve_pct": houve_pct,
            "tempo_exec": tempo_exec,
            "origem_label": origem_label,
            "timestamp": datetime.now().strftime("%Y%m%d_%H%M%S"),
            "data_hora_log": datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
        }

        if erros:
            qtd_dup = sum(1 for e in erros if "DUPLICADA" in e["Motivo"])
            if qtd_dup:
                st.toast(f"Atenção: {qtd_dup} UC(s) duplicada(s) e {len(erros) - qtd_dup} outro(s) erro(s).", icon="⚠️")
            else:
                st.toast(f"Atenção: {len(erros)} erro(s) encontrado(s).", icon="⚠️")
        else:
            fechou_certo = (not houve_pct) or (round(soma_pct, 2) == 100.00)
            if efeito_data and fechou_certo:
                st.session_state.contador_sucessos_data += 1
                disparar_efeito = ((st.session_state.contador_sucessos_data - 1) % 4 == 0)

                if disparar_efeito:
                    if efeito_data == "neve":
                        st.snow()
                        st.toast(f"Rateio validado no espírito natalino! {len(dados)} UCs em {tempo_exec:.2f}s.", icon="🎄")
                    elif efeito_data == "baloes":
                        st.balloons()
                        st.toast(f"Sucesso comemorativo! {len(dados)} UCs em {tempo_exec:.2f}s.", icon="🎉")
                else:
                    st.toast(f"Sucesso! {len(dados)} UCs validadas em {tempo_exec:.2f}s.", icon="✅")
            else:
                st.toast(f"Sucesso! {len(dados)} UCs validadas em {tempo_exec:.2f}s.", icon="✅")

# --- Exibição Persistente dos Resultados ---
resultado = st.session_state.resultado_validacao

if resultado is not None:
    dados = resultado["dados"]
    erros = resultado["erros"]
    soma_pct = resultado["soma_pct"]
    houve_pct = resultado["houve_pct"]
    tempo_exec = resultado["tempo_exec"]
    origem_lbl = resultado.get("origem_label", "Lista Colada")
    nome_padrao = f"rateio_convertido_{resultado['timestamp']}"

    st.markdown("---")

    if erros:
        qtd_duplicadas = sum(1 for e in erros if "DUPLICADA" in e["Motivo"])
        c1, c2, c3 = st.columns(3)
        c1.metric("Registros Válidos", len(dados))
        c2.metric("Erros / Duplicadas", f"{len(erros)} ({qtd_duplicadas} dup.)" if qtd_duplicadas else len(erros))
        c3.metric("Status", "Corrigir")

        st.error(
            f"O processamento foi interrompido! Foram identificados **{len(erros)}** problema(s) "
            f"(incluindo **{qtd_duplicadas}** UC(s) duplicada(s)). Corrija antes de gerar o arquivo final."
            if qtd_duplicadas
            else f"O processamento foi interrompido! Foram identificadas **{len(erros)}** "
            "Unidades Consumidoras que não constam na base de dados."
        )

        nome_col_linha = "Linha do Excel" if origem_lbl == "Excel" else "Linha"
        df_erros = pd.DataFrame(erros).rename(columns={"Linha": nome_col_linha})
        st.dataframe(df_erros, use_container_width=True, hide_index=True)

        linhas_log = [
            f"=== RELATORIO DE ERROS ({origem_lbl.upper()}) - {resultado['data_hora_log']} ===",
            "O arquivo final NAO foi gerado porque os seguintes dados precisam de revisao:\n",
            f"{nome_col_linha.upper():<15} | {'CONTEUDO ORIGINAL':<40} | MOTIVO DO PROBLEMA",
            "-" * 110,
        ]
        for e in erros:
            linhas_log.append(f"Linha {e['Linha']:<9} | {e['Conteúdo Original']:<40} | {e['Motivo']}")

        st.download_button(
            label="📥 Baixar relatório de erros (erros_validacao.txt)",
            data="\n".join(linhas_log).encode("utf-8"),
            file_name="erros_validacao.txt",
            mime="text/plain",
            use_container_width=True,
        )
    elif not dados:
        st.error("Nenhum dado válido foi encontrado.")
    else:
        saldo_pct = round(soma_pct - 100.0, 2)
        saldo_str = f"{saldo_pct:+.2f}%".replace(".", ",") if (houve_pct and saldo_pct != 0) else "0,00%"

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("UCs Validadas", f"{len(dados):,}".replace(",", "."))
        m2.metric("Soma Percentuais", f"{soma_pct:.2f}%".replace(".", ","))
        m3.metric("Status", "Pronto" if (not houve_pct or round(soma_pct, 2) == 100.00) else "Atenção")
        m4.metric("Saldo p/ 100%", saldo_str if houve_pct else "—")

        if houve_pct:
            progresso = max(0.0, min(soma_pct / 100.0, 1.0))
            st.progress(progresso, text=f"Fechamento do rateio: {soma_pct:.2f}% de 100,00%".replace(".", ","))

        if len(dados) > 3000:
            st.warning(f"Atenção: você inseriu **{len(dados)}** linhas (limite recomendado: 3.000).")

        if houve_pct and round(soma_pct, 2) != 100.00:
            if abs(saldo_pct) == 0.01:
                st.warning(
                    f"Quase lá! O somatório deu **{round(soma_pct, 2):.2f}%** — diferença de apenas "
                    f"**{saldo_str}** (aquele clássico arredondamento do Excel)."
                )
            else:
                st.warning(
                    f"Atenção! O somatório dos percentuais é de **{round(soma_pct, 2):.2f}%** e **não deu 100%**."
                )
        else:
            st.success(f"Tudo certo! **{len(dados)}** registros validados e prontos para download.")

        conteudo_final = "\n".join(f"{uc};{pct}" for uc, pct in dados) + "\n"

        c_dl1, c_dl2 = st.columns(2)
        with c_dl1:
            st.download_button(
                label="📥 Baixar arquivo CSV",
                data=conteudo_final.encode("utf-8"),
                file_name=f"{nome_padrao}.csv",
                mime="text/csv",
                use_container_width=True,
            )
        with c_dl2:
            st.download_button(
                label="📥 Baixar arquivo TXT",
                data=conteudo_final.encode("utf-8"),
                file_name=f"{nome_padrao}.txt",
                mime="text/plain",
                use_container_width=True,
            )

        with st.expander("👁 Prévia em tabela"):
            df_saida = pd.DataFrame(dados, columns=["UC_ANEEL", "PERCENTUAL"])
            st.dataframe(df_saida, use_container_width=True, hide_index=True)

        with st.expander("📋 Copiar resultado em 1 clique"):
            st.code(conteudo_final, language="text")
