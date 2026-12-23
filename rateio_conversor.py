import streamlit as st
import pandas as pd
import re
import os
from datetime import datetime

# --- Configuração da Página ---
st.set_page_config(
    page_title="Conversor de UC – GD Goiás",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- CSS Customizado (Visual Moderno) ---
st.markdown(
    """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

        html, body, [class*="css"] {
            font-family: 'Inter', 'Segoe UI', sans-serif;
        }

        .block-container {
            padding-top: 2rem;
            padding-bottom: 2.5rem;
            max-width: 1100px;
        }

        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, #0D1F36 0%, #142E4F 100%);
            border-right: 1px solid rgba(255, 255, 255, 0.08);
        }
        section[data-testid="stSidebar"] * {
            color: #E6EEF8;
        }
        section[data-testid="stSidebar"] .stButton > button {
            background: rgba(255, 255, 255, 0.10);
            border: 1px solid rgba(255, 255, 255, 0.18);
            color: #FFFFFF;
            border-radius: 10px;
            font-weight: 600;
            transition: all 0.2s ease;
        }
        section[data-testid="stSidebar"] .stButton > button:hover {
            background: rgba(109, 184, 255, 0.25);
            border-color: #6DB8FF;
            transform: translateY(-1px);
        }

        .hero-card {
            background: linear-gradient(135deg, #10243E 0%, #1D4E89 100%);
            padding: 1.6rem 2rem;
            border-radius: 16px;
            color: white;
            margin-bottom: 1.5rem;
            box-shadow: 0 8px 24px rgba(16, 36, 62, 0.18);
        }
        .hero-badge {
            display: inline-block;
            background: rgba(109, 184, 255, 0.2);
            color: #9ED0FF;
            padding: 4px 12px;
            border-radius: 999px;
            font-size: 0.75rem;
            font-weight: 600;
            letter-spacing: 0.06em;
            text-transform: uppercase;
            margin-bottom: 0.6rem;
        }
        .hero-title {
            font-size: 1.85rem;
            font-weight: 700;
            margin: 0;
            line-height: 1.2;
        }
        .hero-subtitle {
            color: #CFE0F5;
            font-size: 0.95rem;
            margin-top: 0.35rem;
            margin-bottom: 0;
        }

        .sidebar-status {
            background: rgba(255, 255, 255, 0.07);
            border: 1px solid rgba(255, 255, 255, 0.12);
            border-radius: 12px;
            padding: 14px 16px;
            margin: 12px 0;
        }
        .sidebar-status-label {
            font-size: 0.7rem;
            font-weight: 700;
            letter-spacing: 0.08em;
            color: #8FB2D9;
            margin-bottom: 6px;
        }
        .sidebar-status-value {
            font-size: 1.35rem;
            font-weight: 700;
            color: #4ADE80;
            margin: 0;
        }
        .sidebar-status-sub {
            font-size: 0.78rem;
            color: #B9CDE3;
            margin-top: 4px;
        }

        textarea {
            font-family: 'Consolas', 'Fira Code', monospace !important;
            font-size: 0.95rem !important;
            border-radius: 12px !important;
            border: 1px solid rgba(100, 116, 139, 0.35) !important;
            padding: 14px !important;
        }
        textarea:focus {
            border-color: #2563EB !important;
            box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.15) !important;
        }

        div[data-testid="stButton"] > button[kind="primary"] {
            background: linear-gradient(135deg, #16A34A 0%, #15803D 100%);
            border: none;
            border-radius: 10px;
            font-weight: 600;
            font-size: 0.95rem;
            padding: 0.65rem 1.2rem;
            box-shadow: 0 4px 14px rgba(22, 163, 74, 0.25);
            transition: all 0.2s ease;
        }
        div[data-testid="stButton"] > button[kind="primary"]:hover {
            transform: translateY(-1px);
            box-shadow: 0 6px 18px rgba(22, 163, 74, 0.35);
        }

        div[data-testid="stDownloadButton"] > button {
            border-radius: 10px;
            font-weight: 600;
            padding: 0.6rem 1.2rem;
            transition: all 0.2s ease;
        }

        div[data-testid="stMetric"] {
            background: rgba(148, 163, 184, 0.08);
            border: 1px solid rgba(148, 163, 184, 0.22);
            border-radius: 12px;
            padding: 14px 18px;
        }

        footer {visibility: hidden;}
        #MainMenu {visibility: hidden;}
    </style>
    """,
    unsafe_allow_html=True,
)

# --- Pré-compilação de Regex ---
PADRAO_NAO_DIGITOS = re.compile(r"\D")
PADRAO_ESPACOS = re.compile(r"\s+")
PADRAO_FLOAT_PONTO = re.compile(r"^\d+\.\d+$")

ARQUIVO_PARQUET = "base_mapeamento.parquet"
ARQUIVO_CSV = "base_mapeamento.csv"


def _normalizar_nome_coluna(nome: str) -> str:
    return re.sub(r"[^A-Z0-9]", "", str(nome).upper())


@st.cache_resource(show_spinner="Carregando base de mapeamento (modo econômico de memória)...")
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
        return None, None, None, "Nenhum arquivo de base encontrado (base_mapeamento.parquet ou base_mapeamento.csv)."

    try:
        if tipo == "parquet":
            # Lê apenas os nomes das colunas primeiro (zero consumo de RAM)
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
                return None, None, None, "A base não possui colunas suficientes."

        # Lê SOMENTE as 2 colunas necessárias
        if tipo == "parquet":
            df = pd.read_parquet(caminho, columns=[col_nova, col_antiga])
        else:
            df = pd.read_csv(caminho, sep=";", usecols=[col_nova, col_antiga], dtype=str, encoding="utf-8-sig")

        # Limpeza segura e conversão para int64 (muito mais leve que str/dict/set)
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
        info_origem = f"{os.path.basename(caminho)} ({tipo.upper()})"
        return df_base, total_ucs, info_origem, None

    except Exception as e:
        return None, None, None, f"Erro ao ler a base: {e}"


def processar_texto(conteudo: str, df_base: pd.DataFrame):
    linhas = conteudo.split("\n")
    itens_parsed = []
    relatorio_erros = []

    nao_digitos_sub = PADRAO_NAO_DIGITOS.sub
    espacos_split = PADRAO_ESPACOS.split
    float_ponto_match = PADRAO_FLOAT_PONTO.match

    for idx, linha in enumerate(linhas, start=1):
        linha_limpa = linha.strip()
        if not linha_limpa:
            continue

        partes = espacos_split(linha_limpa)
        uc_crua = None
        percentual_float = 0.0
        uc_encontrada = False

        for parte in partes[:2]:
            if (
                "," in parte
                or float_ponto_match(parte)
                or (parte.isdigit() and len(parte) <= 3 and int(parte) <= 100)
            ):
                try:
                    percentual_float = float(parte.replace(",", "."))
                except ValueError:
                    percentual_float = 0.0
            else:
                uc_crua = nao_digitos_sub("", parte)
                if uc_crua:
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

    # Busca vetorizada apenas para as UCs coladas (baixíssimo consumo de RAM)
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

        percentual_str = f"{percentual_float:.2f}".replace(".", ",")
        dados_processados.append((uc_final, percentual_str))
        soma_percentuais += percentual_float
        if percentual_float > 0:
            houve_percentual = True

    relatorio_erros.sort(key=lambda x: x["Linha"])
    return dados_processados, relatorio_erros, soma_percentuais, houve_percentual


# --- Carregamento da Base ---
df_base, total_ucs, info_origem, erro_base = carregar_base_mapeamento()

# --- Estado Persistente ---
if "texto_entrada" not in st.session_state:
    st.session_state.texto_entrada = ""
if "resultado_validacao" not in st.session_state:
    st.session_state.resultado_validacao = None


def limpar_entrada():
    st.session_state.texto_entrada = ""
    st.session_state.resultado_validacao = None


# --- Barra Lateral ---
with st.sidebar:
    st.markdown(
        """
        <div style="margin-bottom: 10px;">
            <div style="font-size: 0.78rem; font-weight: 700; letter-spacing: 0.12em; color: #6DB8FF;">⚡ GD GOIÁS</div>
            <div style="font-size: 1.55rem; font-weight: 700; color: #FFFFFF; line-height: 1.2;">Conversor de UC</div>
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
                <div class="sidebar-status-label">● BASE ATIVA</div>
                <div class="sidebar-status-value">{total_fmt}</div>
                <div class="sidebar-status-sub">UCs ANEEL carregadas<br>Fonte: <b>{info_origem}</b></div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    if st.button("↻ Recarregar base", use_container_width=True):
        st.cache_resource.clear()
        st.rerun()

    st.markdown("<div style='height: 1.5rem;'></div>", unsafe_allow_html=True)
    st.markdown(
        """
        <div style="font-size: 0.78rem; color: #9FB8D2; line-height: 1.5;">
            <b>Formato de saída:</b><br>
            <code>UC_15_DIGITOS;PERCENTUAL</code><br>
            Separador ponto e vírgula e 2 casas decimais.
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.divider()
    agora = datetime.now()
    if agora.weekday() == 4 and agora.hour >= 8:
        st.markdown(
            "<div style='color:#FF85C0; font-weight:700; font-size:0.85rem;'>Sexta Feita, 8:00... quem fez... fez...</div>",
            unsafe_allow_html=True,
        )
    else:
        st.caption("Idealizado por Naelsen Pinho do Nascimento • 2026 PROMAX")


# --- Cabeçalho Principal ---
st.markdown(
    """
    <div class="hero-card">
        <div class="hero-badge">Validação & Formatação</div>
        <h1 class="hero-title">Processar Rateio de UCs</h1>
        <p class="hero-subtitle">Cole a lista de Unidades Consumidoras e percentuais para validar na base ANEEL e gerar os arquivos CSV e TXT padronizados.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

if erro_base:
    st.stop()

# --- Área de Entrada ---
conteudo_input = st.text_area(
    "Lista de entrada (UC e Percentual):",
    key="texto_entrada",
    height=300,
    placeholder="Exemplo:\n12345678 50,00\n98765432 50,00",
)

linhas_validas = [l for l in conteudo_input.split("\n") if l.strip()] if conteudo_input.strip() else []

col_info, col_btn1, col_btn2 = st.columns([2, 2.2, 1.2])
with col_info:
    st.markdown(
        f"<div style='padding-top:10px; font-size:0.9rem; color:#64748B;'><b>{len(linhas_validas)}</b> linha{'s' if len(linhas_validas) != 1 else ''} inserida{'s' if len(linhas_validas) != 1 else ''}</div>",
        unsafe_allow_html=True,
    )
with col_btn1:
    btn_validar = st.button("✔ Validar e gerar arquivos", type="primary", use_container_width=True)
with col_btn2:
    st.button("🗑 Limpar", on_click=limpar_entrada, use_container_width=True)

# --- Processamento (salva no session_state para não sumir ao baixar) ---
if btn_validar:
    if not conteudo_input.strip():
        st.session_state.resultado_validacao = None
        st.warning("Por favor, insira ou cole os dados para processar.")
    else:
        dados, erros, soma_pct, houve_pct = processar_texto(conteudo_input, df_base)
        st.session_state.resultado_validacao = {
            "dados": dados,
            "erros": erros,
            "soma_pct": soma_pct,
            "houve_pct": houve_pct,
            "timestamp": datetime.now().strftime("%Y%m%d_%H%M%S"),
            "data_hora_log": datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
        }

# --- Exibição dos Resultados (persistente após download) ---
resultado = st.session_state.resultado_validacao

if resultado is not None:
    dados = resultado["dados"]
    erros = resultado["erros"]
    soma_pct = resultado["soma_pct"]
    houve_pct = resultado["houve_pct"]
    nome_padrao = f"rateio_convertido_{resultado['timestamp']}"

    st.markdown("---")

    if erros:
        c1, c2 = st.columns(2)
        c1.metric("Registros Válidos", len(dados))
        c2.metric("Erros Encontrados", len(erros))

        st.error(
            f"O processamento foi interrompido! Foram identificadas **{len(erros)}** "
            "Unidades Consumidoras que não constam na base de dados."
        )
        st.dataframe(pd.DataFrame(erros), use_container_width=True, hide_index=True)

        linhas_log = [
            f"=== RELATORIO DE ERROS DE PLANILHA - {resultado['data_hora_log']} ===",
            "O arquivo final NAO foi gerado porque os seguintes dados nao batem com a planilha:\n",
            f"{'LINHA':<7} | {'CONTEUDO ORIGINAL':<40} | MOTIVO DO PROBLEMA",
            "-" * 100,
        ]
        for e in erros:
            linhas_log.append(f"Linha {e['Linha']:<2} | {e['Conteúdo Original']:<40} | {e['Motivo']}")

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
        m1, m2, m3 = st.columns(3)
        m1.metric("UCs Validadas", f"{len(dados):,}".replace(",", "."))
        m2.metric("Soma dos Percentuais", f"{soma_pct:.2f}%".replace(".", ","))
        m3.metric("Status", "Pronto" if (not houve_pct or round(soma_pct, 2) == 100.00) else "Atenção")

        if len(dados) > 3000:
            st.warning(f"Atenção: você inseriu **{len(dados)}** linhas (limite recomendado: 3.000).")

        if houve_pct and round(soma_pct, 2) != 100.00:
            st.warning(
                f"Atenção! O somatório dos percentuais é de **{round(soma_pct, 2):.2f}%** e **não deu 100%**."
            )
        else:
            st.success(f"Tudo certo! **{len(dados)}** registros validados e prontos para download.")

        df_saida = pd.DataFrame(dados, columns=["UC_ANEEL", "PERCENTUAL"])
        with st.expander("👁 Visualizar prévia dos dados gerados"):
            st.dataframe(df_saida, use_container_width=True, hide_index=True)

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
