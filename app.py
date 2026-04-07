import streamlit as st
import pandas as pd
import plotly.express as px

# 1. CONFIGURAÇÃO DA PÁGINA
st.set_page_config(page_title="Data Engineering Hub | Denise Silva", layout="wide")

st.title("Meu Segundo Dashboard de BI")
st.header("Denise da Cunha Silva")

# FUNÇÃO DE FORMATAÇÃO MONETÁRIA BRASILEIRA (R$)
def formatar_real(valor):
    v = f"{valor:,.2f}"
    return f"R$ {v.replace(',', 'X').replace('.', ',').replace('X', '.')}"

# 2. FILTROS (SIDEBAR)
with st.sidebar:
    st.header("Parâmetros de Análise")
    valor_selecionado = st.slider("Meta Mínima por Venda (R$)", 0, 10000, 500)
    st.divider()
    st.write(f"Filtro ativo: {formatar_real(valor_selecionado)}")

# 3. CARREGAMENTO DO ARQUIVO
arquivo = st.file_uploader("Selecione o arquivo CSV para processamento", type=["csv"])

if arquivo is not None:
    # --- A. EXTRAÇÃO ---
    dados = pd.read_csv(arquivo)
    
    # --- B. TRANSFORMAÇÃO & SANEAMENTO (ETL) ---
    correcao_uf = {
        'Joinville': 'SC', 'Rio de Janeiro': 'RJ', 'Porto Alegre': 'RS',
        'São Paulo': 'SP', 'Curitiba': 'PR', 'Belo Horizonte': 'MG', 'Florianópolis': 'SC'
    }
    dados['estado'] = dados['cidade'].map(correcao_uf).fillna(dados['estado'])
    dados['data_venda'] = pd.to_datetime(dados['data_venda'])
    dados['mes_ano'] = dados['data_venda'].dt.to_period('M').astype(str)
    dados['calculo_ok'] = abs((dados['quantidade'] * dados['valor_unitario']) - dados['valor_total']) < 0.01

    dados = dados.dropna(subset=['valor_total', 'cliente', 'estado'])
    dados_filtrados = dados[dados['valor_total'] >= valor_selecionado].copy()

    # --- NOVIDADE: CÁLCULO DO FATURAMENTO TOTAL ---
    faturamento_total = dados_filtrados['valor_total'].sum()
    ticket_medio = dados_filtrados['valor_total'].mean() if not dados_filtrados.empty else 0

    # Exibindo os "Big Numbers" no topo
    m1, m2 = st.columns(2)
    m1.metric("Faturamento Total Acumulado", formatar_real(faturamento_total))
    m2.metric("Ticket Médio (Filtrado)", formatar_real(ticket_medio))
    st.divider()

    # --- C. VISUALIZAÇÃO 1: EVOLUÇÃO MENSAL ---
    st.subheader("📈 Evolução Mensal: Top 10 Clientes")
    
    top_10_nomes = dados_filtrados.groupby('cliente')['valor_total'].sum().nlargest(10).index
    df_top10 = dados_filtrados[dados_filtrados['cliente'].isin(top_10_nomes)]
    
    df_grafico_tempo = (df_top10.groupby(['mes_ano', 'cliente'])['valor_total']
                        .sum().reset_index().sort_values('mes_ano'))
    df_grafico_tempo['valor_formatado'] = df_grafico_tempo['valor_total'].apply(formatar_real)

    fig_evolucao = px.bar(df_grafico_tempo, x="mes_ano", y="valor_total", color="cliente",
                          title="Faturamento Mensal Empilhado", barmode='stack',
                          hover_data={'valor_total': False, 'valor_formatado': True},
                          labels={'valor_total': 'Total (R$)', 'mes_ano': 'Mês'})
    
    st.plotly_chart(fig_evolucao, use_container_width=True)

    # --- D. VISUALIZAÇÃO 2: ANÁLISE GEOGRÁFICA (UF) ---
    st.divider()
    col_mapa, col_rank = st.columns([2, 1])

    df_uf = dados_filtrados.groupby('estado')['valor_total'].sum().reset_index()
    df_uf['valor_formatado'] = df_uf['valor_total'].apply(formatar_real)

    with col_mapa:
        st.subheader("🌎 Distribuição por Estado")
        fig_uf = px.treemap(df_uf, path=['estado'], values='valor_total',
                            color='valor_total', color_continuous_scale='Viridis',
                            hover_data={'valor_total': False, 'valor_formatado': True})
        st.plotly_chart(fig_uf, use_container_width=True)

    with col_rank:
        st.subheader("🏆 Ranking de Faturamento")
        df_rank = df_uf.sort_values('valor_total', ascending=False)
        df_rank['Total'] = df_rank['valor_total'].apply(formatar_real)
        
        # Alteração recomendada: "estado" -> "Estado"
        df_rank_visual = df_rank[['estado', 'Total']].rename(columns={'estado': 'Estado'})
        st.dataframe(df_rank_visual, hide_index=True)

    # --- E. EXERCÍCIO 4 (LITERAL) ---
    with st.expander("Instruções de Uso"):
        st.write("Execute o programa localmente usando o comando `streamlit run app.py` no terminal.")

else:
    st.warning("Aguardando o arquivo CSV para gerar a inteligência de dados.")