# monitor-sentimento-nlp
Dashboard interativo de análise de sentimento para e-commerce utilizando Python, NLP (spaCy) e Streamlit

#  E-commerce Sentiment Monitor (NLP)

Este projeto utiliza **Processamento de Linguagem Natural (NLP)** para analisar o sentimento de clientes de e-commerce brasileiros. Desenvolvido como uma Prova de Conceito (POC) aplicável a negócios locais.

##  Tecnologias
* **Python** (Core)
* **Streamlit** (Interface Web)
* **spaCy** (Processamento de Linguagem Natural)
* **Pandas** (Manipulação de Dados)
* **WordCloud & Plotly** (Visualização)

##  Como rodar o projeto
1. Clone o repositório: `git clone https://github.com/leoSinhorine/Monitor_Inteligente_de_Sentimento`
2. Instale as dependências: `pip install -r requirements.txt`
3. Baixe o dataset da Olist no Kaggle e coloque na pasta raiz.
4. Execute o app: `python -m streamlit run app.py`

##  Conceitos Aplicados
* Remoção de stopwords e pontuação.
* Sentimento definido pela nota do cliente: 4 e 5 positivo, 3 neutro, 1 e 2 negativo.
* Termos mais citados nos 40.977 comentários, filtrados com o tokenizador e as stopwords do spaCy.
* Visualização de dados para tomada de decisão de negócio.