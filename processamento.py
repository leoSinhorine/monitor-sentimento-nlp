import pandas as pd
import spacy
import re

# Carrega o modelo de português do Spacy
nlp = spacy.load("pt_core_news_sm")

def limpar_texto(texto):
    if not isinstance(texto, str):
        return ""
    
    # 1. Remove menções e URLs
    texto = re.sub(r"http\S+|@\S+", "", texto)
    
    # 2. Tokenização e remoção de Stopwords
    doc = nlp(texto.lower())
    tokens = [token.lemma_ for token in doc if not token.is_stop and not token.is_punct and token.is_alpha]
    
    return " ".join(tokens)

