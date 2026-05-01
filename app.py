import streamlit as st
import pandas as pd
import plotly.express as px
from wordcloud import WordCloud
import matplotlib.pyplot as plt
import spacy

st.set_page_config(page_title="NLP Dashboard - E-commerce", layout="wide")

@st.cache_data
def load_data():
    # Carrega o dataset do Kaggle 
    df = pd.read_csv("olist_order_reviews_dataset.csv")
    df = df.dropna(subset=['review_comment_message'])
    
    # Criando a lógica de sentimento baseada na nota (score)
    def rotular_sentimento(score):
        if score >= 4: return "Positivo"
        elif score == 3: return "Neutro"
        else: return "Negativo"
    
    df['Sentiment'] = df['review_score'].apply(rotular_sentimento)
    return df

df = load_data()

# --- SIDEBAR ---
st.sidebar.header("Filtros")
sentimento_selecionado = st.sidebar.multiselect(
    "Selecione o Sentimento:",
    options=df["Sentiment"].unique(),
    default=df["Sentiment"].unique()
)

df_filtrado = df[df["Sentiment"].isin(sentimento_selecionado)]

# --- LAYOUT PRINCIPAL ---
st.title("🚀 Sentiment Analysis Dashboard")
st.markdown(f"Analisando **{len(df_filtrado)}** feedbacks de clientes.")

# Métricas principais
col1, col2, col3 = st.columns(3)
col1.metric("Total de Reviews", len(df_filtrado))
col2.metric("Média de Nota", round(df_filtrado["review_score"].mean(), 2))
col3.metric("Positivos", f"{len(df_filtrado[df_filtrado['Sentiment']=='Positivo'])}")

# --- GRÁFICOS ---
# Criamos as colunas aqui para organizar o layout
c1, c2 = st.columns(2)

# Carrega o modelo de português
try:
    nlp = spacy.load("pt_core_news_sm")
except:
    st.error("Erro: Modelo do Spacy não encontrado. Rode 'python -m spacy download pt_core_news_sm' no terminal.")

def gerar_nuvem_limpa(dataframe):
    # Pegamos os primeiros 500 comentários para manter a performance
    texto_bruto = " ".join(review for review in dataframe.review_comment_message.head(500))
    doc = nlp(texto_bruto.lower())
    
    # PENEIRA NLP: Filtra palavras inúteis
    palavras_filtradas = [token.text for token in doc if not token.is_stop and not token.is_punct and len(token.text) > 3]
    
    texto_final = " ".join(palavras_filtradas)
    wordcloud = WordCloud(background_color="white", width=800, height=400, colormap='viridis').generate(texto_final)
    return wordcloud

with c1:
    st.subheader("Proporção de Sentimentos")
    fig = px.pie(df_filtrado, names='Sentiment', hole=0.4, 
                 color_discrete_map={'Positivo':'#2ecc71', 'Neutro':'#f1c40f', 'Negativo':'#e74c3c'})
    st.plotly_chart(fig, use_container_width=True)

with c2:
    st.subheader("Nuvem de Palavras (Filtrada pelo NLP)")
    if not df_filtrado.empty:
        with st.spinner('Limpando palavras inúteis...'):
            wc = gerar_nuvem_limpa(df_filtrado)
            fig_wc, ax = plt.subplots()
            ax.imshow(wc, interpolation='bilinear')
            ax.axis("off")
            st.pyplot(fig_wc)
    else:
        st.warning("Sem dados para gerar a nuvem.")

st.divider()
st.subheader("Amostra dos Dados")
st.dataframe(df_filtrado[['review_score', 'review_comment_message', 'Sentiment']].head(50), use_container_width=True)

# --- SEÇÃO DE INSIGHTS DETALHADOS ---
st.divider()
st.header("🔍 O que os clientes estão dizendo?")

# Criamos duas colunas: uma para o que é bom, outra para o que é ruim
col_positivo, col_negativo = st.columns(2)

with col_positivo:
    st.success("🌟 Principais Elogios (Nota 5)")
    # Pegamos os 5 comentários mais recentes com nota máxima
    elogios = df_filtrado[df_filtrado['review_score'] == 5]['review_comment_message'].head(5)
    if not elogios.empty:
        for msg in elogios:
            st.markdown(f"✅ *\"{msg}\"*")
    else:
        st.write("Nenhum elogio encontrado com os filtros atuais.")

with col_negativo:
    st.error("⚠️ Principais Reclamações (Nota 1)")
    # Pegamos os 5 comentários mais recentes com nota mínima
    reclamacoes = df_filtrado[df_filtrado['review_score'] == 1]['review_comment_message'].head(5)
    if not reclamacoes.empty:
        for msg in reclamacoes:
            st.markdown(f"❌ *\"{msg}\"*")
    else:
        st.write("Nenhuma reclamação encontrada com os filtros atuais.")