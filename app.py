import streamlit as st
import pandas as pd
import plotly.express as px

st.title("Meu Segundo Dashboard de BI")
st.header("Denise da Cunha Silva")

valor_selecionado = st.slider("Meta de Vendas", 0, 100)
st.metric("Valor da Meta:", valor_selecionado)

col1, col2 = st.columns(2)

arquivo = col1.file_uploader("Faça o upload do seu CSV aqui")

if arquivo is not None:

    # 1. Lê o arquivo e mostra o dataframe na col2
    dados = pd.read_csv(arquivo)
    col2.dataframe(dados)

    # 2. Cria o agrupamento top_10 e a coluna valor_formatado
    top_10 = dados.groupby('cliente')['valor_total'].sum().sort_values(ascending=False).head(10).reset_index()
    top_10['valor_formatado'] = top_10['valor_total'].apply(lambda x: f'R$ {x:,.2f}'.replace(',', 'X').replace('.', ',').replace('X', '.'))
    
    # 3. Cria a 'fig' com px.line e usa o st.plotly_chart(fig)
    fig = px.line(top_10, 
              x="cliente", 
              y="valor_total", 
              hover_data=["valor_formatado"], # Mostra o valor bonito no mouse
              title="Top 10 Clientes") 
    col2.plotly_chart(fig)

    # 4. Adiciona o st.expander de instruções
    with st.expander("Instruções de Uso"):
         st.write("Execute o programa localmente usando o comando `streamlit run app.py` no terminal.")