import streamlit as st
import pandas as pd

# Configurações da página
st.set_page_config(page_title="Relatório de Captura", layout="wide")
st.title("📄 Relatório de Produtividade na Captura de Documentos")

# Função para formatação brasileira


def formatar_br(x):
    try:
        return f"{float(x):,.2f}".replace(".", "#").replace(",", ".").replace("#", ",")
    except (ValueError, TypeError):
        return "–"


# Carregar o arquivo com média por operador
url = "https://docs.google.com/spreadsheets/d/e/2PACX-1vRkz35E3CoIMUbrb4PV95Ej_-aa1ou553D801KN7XtcxbTSw5T4HacGpnYGwWXW50Ssrf3OdHSzDNcp/pub?output=csv"
df = pd.read_csv(url)

# ============================
# SEÇÃO 1 – MELHOR OPERADOR por documento + scanner
# ============================

st.subheader("🔍 Melhor operador por tipo de documento e scanner")

# Calcular média de produtividade por operador
df_relatorio = df.groupby(["codigo_documento", "cod_scanner", "operador"])[
    "qtd_folhas"].mean().reset_index()

# Renomear e arredondar
df_relatorio.rename(columns={"qtd_folhas": "media_qtd_folhas"}, inplace=True)
df_relatorio["media_qtd_folhas"] = df_relatorio["media_qtd_folhas"].round(2)

# Obter o melhor operador por documento + scanner
df_melhores = df_relatorio.sort_values(by="media_qtd_folhas", ascending=False)\
    .groupby(["codigo_documento", "cod_scanner"]).head(1).reset_index(drop=True)

# Filtros interativos
documentos = df_melhores["codigo_documento"].unique()
documento_escolhido = st.selectbox(
    "Selecione o tipo de documento:", documentos)

scanners_filtrados = df_melhores[df_melhores["codigo_documento"]
                                 == documento_escolhido]["cod_scanner"].unique()
scanner_escolhido = st.selectbox("Selecione o scanner:", scanners_filtrados)

# Aplicar filtro final
df_final = df_melhores[
    (df_melhores["codigo_documento"] == documento_escolhido) &
    (df_melhores["cod_scanner"] == scanner_escolhido)
].copy()

# Formatar coluna numérica
df_final["media_qtd_folhas"] = df_final["media_qtd_folhas"].apply(formatar_br)

# Exibir resultado
st.markdown("**Melhor operador para essa formação:**")
st.dataframe(df_final.reset_index(drop=True), use_container_width=True)


# ============================
# SEÇÃO 2 – PRODUTIVIDADE DIÁRIA POR SCANNER
# ============================

st.subheader("📈 Média diária de produtividade por scanner")

# Carregar os dados brutos para essa análise
# <-- Substitua com seu arquivo original
df_bruto = pd.read_csv("ProducaoDigitalizacao.csv")

# Garantir que 'qtd_folhas' seja numérico
df_bruto['qtd_folhas'] = pd.to_numeric(df_bruto['qtd_folhas'], errors='coerce')

# Agrupar por scanner e data, somando folhas do dia
df_dia = df_bruto.groupby(['cod_scanner', 'dt_captura'])[
    'qtd_folhas'].sum().reset_index()

# Calcular a média diária por scanner
df_media_diaria = df_dia.groupby('cod_scanner')[
    'qtd_folhas'].mean().reset_index()
df_media_diaria.rename(
    columns={'qtd_folhas': 'media_diaria_qtd_folhas'}, inplace=True)

# Formatar os valores
df_media_diaria['media_diaria_qtd_folhas'] = df_media_diaria['media_diaria_qtd_folhas'].apply(
    formatar_br)

# Exibir a tabela
st.dataframe(df_media_diaria, use_container_width=True)
