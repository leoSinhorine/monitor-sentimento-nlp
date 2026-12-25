from base64 import b64encode
from collections import Counter
from html import escape

import pandas as pd
import plotly.graph_objects as go
import spacy
import streamlit as st
from wordcloud import WordCloud

CORES = {"Positivo": "#10d583", "Negativo": "#ff3b4e", "Neutro": "#7d8fc4"}
CORES_NOTAS = {5: "#10d583", 4: "#35c94a", 3: "#e0d21b", 2: "#ff9417", 1: "#ff3b4e"}
MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]
MINIMO_POR_MES = 100  # meses com poucos comentários distorcem a evolução

st.set_page_config(page_title="Monitor de Sentimentos", page_icon="🧠", layout="wide")

st.markdown(
    """
    <style>
    .stApp{background:radial-gradient(1100px 600px at 85% -10%,#13247a55,transparent),#030a26}
    header[data-testid="stHeader"]{background:transparent}
    .block-container{padding-top:1.6rem;max-width:1500px}
    [class*="st-key-card"]{background:linear-gradient(160deg,#0a1a52cc,#050f36cc);
      border:1px solid #24429a80;border-radius:16px;padding:.8rem 1.1rem;gap:.5rem}
    .st-key-card_proporcao,.st-key-card_nuvem{min-height:300px}
    .st-key-card_nuvem img{max-height:235px;object-fit:contain}
    .topo{display:flex;justify-content:space-between;align-items:center;gap:1rem;flex-wrap:wrap}
    .topo h1{font-size:1.9rem;margin:0;padding:0}
    .topo p{margin:.2rem 0 0;color:#a9b6e6}
    .selo{background:linear-gradient(90deg,#1b2fb8,#4a35ff);border:1px solid #6d7dff;border-radius:999px;
      padding:.55rem 1.3rem;font-weight:700;white-space:nowrap}
    .kpi-nome{color:#c3cdf2;font-size:.95rem}
    .kpi-valor{font-size:2.1rem;font-weight:700;line-height:1.25}
    .kpi-valor small{font-size:1.1rem;font-weight:400;color:#c3cdf2}
    .kpi img{display:block;width:100%;height:40px;margin-top:.3rem}
    .titulo{font-size:1.1rem;font-weight:600}
    .legenda{display:flex;flex-direction:column;gap:.8rem;justify-content:center;height:235px}
    .legenda div{border-left:4px solid var(--cor);padding-left:.8rem;line-height:1.4}
    .legenda b{display:block}
    .legenda span{color:#a9b6e6}
    .fala{border-left:3px solid var(--cor);padding:.35rem .8rem;margin:.6rem 0;color:#dbe2ff}
    </style>
    """,
    unsafe_allow_html=True,
)


def inteiro(valor):
    return f"{valor:,.0f}".replace(",", ".")


def decimal(valor, casas=1):
    return f"{valor:.{casas}f}".replace(".", ",")


def rotulo_mes(data):
    return f"{MESES[data.month - 1]}/{data:%y}"


@st.cache_data
def carregar_dados():
    df = pd.read_csv("olist_order_reviews_dataset.csv", parse_dates=["review_creation_date"])
    df = df.dropna(subset=["review_comment_message"])
    # O sentimento vem da nota do cliente: 4-5 positivo, 3 neutro, 1-2 negativo.
    df["Sentimento"] = pd.cut(
        df["review_score"], [0, 2, 3, 5], labels=["Negativo", "Neutro", "Positivo"]
    ).astype(str)
    df["Mes"] = df["review_creation_date"].dt.to_period("M").dt.to_timestamp()
    return df


@st.cache_data(show_spinner="Filtrando as palavras com spaCy...")
def contar_palavras(sentimentos):
    """Conta os termos relevantes de todos os comentários dos sentimentos escolhidos."""
    dados = carregar_dados()
    textos = dados.loc[dados["Sentimento"].isin(sentimentos), "review_comment_message"]
    nlp = spacy.blank("pt")  # tokenizador e stopwords bastam aqui
    palavras = Counter()
    for doc in nlp.pipe(textos.str.lower(), batch_size=2000):
        palavras.update(t.text for t in doc if t.is_alpha and not t.is_stop and len(t) > 3)
    return dict(palavras.most_common(45))


@st.cache_data
def gerar_nuvem(palavras):
    maior = max(palavras.values())

    def cor(word, **_):
        peso = palavras[word] / maior
        return "#22e07a" if peso > 0.45 else "#2fd6c3" if peso > 0.2 else "#3aa0d8"

    nuvem = WordCloud(
        width=1200, height=440, mode="RGBA", background_color=None, color_func=cor,
        prefer_horizontal=1, relative_scaling=0.35, max_font_size=120, margin=12, random_state=7,
    )
    return nuvem.generate_from_frequencies(palavras).to_array()


def minigrafico(serie, cor):
    if len(serie) < 2:
        return ""
    minimo, amplitude = serie.min(), (serie.max() - serie.min()) or 1
    passo = 300 / (len(serie) - 1)
    pontos = " ".join(
        f"{i * passo:.1f},{40 - 34 * (v - minimo) / amplitude:.1f}" for i, v in enumerate(serie)
    )
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 46" preserveAspectRatio="none">'
        f'<polygon points="0,46 {pontos} 300,46" fill="{cor}" opacity=".18"/>'
        f'<polyline points="{pontos}" fill="none" stroke="{cor}" stroke-width="2" vector-effect="non-scaling-stroke"/></svg>'
    )
    return f'<img alt="" src="data:image/svg+xml;base64,{b64encode(svg.encode()).decode()}">'


def cartao(coluna, chave, nome, valor, serie, cor):
    with coluna.container(key=f"card_{chave}"):
        st.html(
            f'<div class="kpi"><div class="kpi-nome">{nome}</div>'
            f'<div class="kpi-valor">{valor}</div>{minigrafico(serie, cor)}</div>'
        )


def mostrar(figura, altura):
    figura.update_layout(
        height=altura, margin=dict(l=0, r=0, t=10, b=0), paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)", font=dict(color="#dbe2ff", size=14), separators=",.",
    )
    st.plotly_chart(figura, width="stretch", config={"displayModeBar": False}, theme=None)


def titulo(texto):
    st.html(f'<div class="titulo">{texto}</div>')


df = carregar_dados()

st.sidebar.header("Filtros")
selecionados = st.sidebar.multiselect("Selecione o sentimento:", list(CORES), default=list(CORES))
filtrado = df[df["Sentimento"].isin(selecionados)]

inicio, fim = df["review_creation_date"].min(), df["review_creation_date"].max()
st.html(
    '<div class="topo"><div><h1>Monitor de Sentimentos</h1>'
    f"<p>Avaliações reais da Olist com comentário · {inicio:%d/%m/%Y} a {fim:%d/%m/%Y}</p></div>"
    '<div class="selo">DADOS &amp; NLP</div></div>'
)

if filtrado.empty:
    st.warning("Escolha ao menos um sentimento no filtro ao lado.")
    st.stop()

# --- INDICADORES ---
por_mes = df.groupby("Mes").size()
meses = por_mes[por_mes >= MINIMO_POR_MES].index
no_periodo = filtrado[filtrado["Mes"].isin(meses)]
positivos = filtrado["Sentimento"].eq("Positivo")

c1, c2, c3 = st.columns(3)
cartao(c1, "total", "Total de avaliações", inteiro(len(filtrado)), no_periodo.groupby("Mes").size(), "#8b4dff")
cartao(c2, "nota", "Média de nota", decimal(filtrado["review_score"].mean(), 2),
       no_periodo.groupby("Mes")["review_score"].mean(), "#1fa2ff")
cartao(c3, "positivos", "Positivas",
       f"{inteiro(positivos.sum())} <small>({decimal(100 * positivos.mean())}%)</small>",
       no_periodo[no_periodo["Sentimento"] == "Positivo"].groupby("Mes").size(), CORES["Positivo"])

# --- PROPORÇÃO E NUVEM ---
c1, c2 = st.columns([4, 5])
with c1.container(key="card_proporcao"):
    titulo("Proporção de sentimentos")
    contagem = filtrado["Sentimento"].value_counts().reindex(
        [s for s in CORES if s in selecionados]
    )
    g, l = st.columns([3, 2])
    with g:
        mostrar(
            go.Figure(go.Pie(
                labels=contagem.index, values=contagem, hole=0.5, sort=False, direction="clockwise",
                marker=dict(colors=[CORES[s] for s in contagem.index], line=dict(color="#071238", width=3)),
                textinfo="none", hovertemplate="%{label}: %{percent:.1%}<extra></extra>", showlegend=False,
            )), 235,
        )
    l.html('<div class="legenda">' + "".join(
        f'<div style="--cor:{CORES[s]}"><b>{s}</b><b>{decimal(100 * n / len(filtrado))}%</b>'
        f"<span>{inteiro(n)}</span></div>" for s, n in contagem.items()
    ) + "</div>")

with c2.container(key="card_nuvem"):
    titulo("Palavras mais citadas (filtradas com spaCy)")
    st.image(gerar_nuvem(contar_palavras(tuple(sorted(selecionados)))), width="stretch")

# --- EVOLUÇÃO E NOTAS ---
c1, c2 = st.columns([2, 1])
with c1.container(key="card_evolucao"):
    titulo("Evolução dos sentimentos no tempo")
    base = df[df["Mes"].isin(meses)]
    partes = pd.crosstab(base["Mes"], base["Sentimento"], normalize="index") * 100
    linhas = go.Figure()
    for s in contagem.index:
        linhas.add_scatter(
            x=[rotulo_mes(m) for m in partes.index], y=partes[s], name=s, mode="lines+markers",
            line=dict(color=CORES[s], width=2.5), marker=dict(size=7),
            hovertemplate="%{x}: %{y:.1f}%",
        )
    linhas.update_yaxes(ticksuffix="%", rangemode="tozero", gridcolor="#1a2c6b", zeroline=False, automargin=True)
    linhas.update_xaxes(type="category", nticks=10, showgrid=False, automargin=True)
    linhas.update_layout(legend=dict(orientation="h", x=1, xanchor="right", y=1.18))
    mostrar(linhas, 215)
    st.caption(f"Meses com pelo menos {MINIMO_POR_MES} comentários.")

with c2.container(key="card_notas"):
    titulo("Distribuição de notas")
    notas = filtrado["review_score"].value_counts(normalize=True).reindex(range(1, 6), fill_value=0) * 100
    barras = go.Figure(go.Bar(
        x=notas, y=[f"{n} ★" for n in notas.index], orientation="h",
        marker=dict(color=[CORES_NOTAS[n] for n in notas.index], cornerradius=5),
        texttemplate="%{x:.1f}%", textposition="outside", cliponaxis=False,
        hovertemplate="%{y}: %{x:.1f}%<extra></extra>",
    ))
    barras.update_xaxes(visible=False, range=[0, notas.max() * 1.25])
    barras.update_yaxes(automargin=True, type="category")
    mostrar(barras, 215)
    st.caption("Positivo: 4 e 5 · Neutro: 3 · Negativo: 1 e 2")

# --- COMENTÁRIOS ---
st.subheader("O que os clientes estão dizendo?")
for coluna, nome, nota, sentimento in zip(
    st.columns(2), ("Elogios (nota 5)", "Reclamações (nota 1)"), (5, 1), ("Positivo", "Negativo")
):
    with coluna.container(key=f"card_falas_{nota}"):
        titulo(nome)
        falas = filtrado.loc[filtrado["review_score"] == nota, "review_comment_message"].head(5)
        if falas.empty:
            st.write("Nenhum comentário com os filtros atuais.")
        for fala in falas:
            st.html(f'<div class="fala" style="--cor:{CORES[sentimento]}">{escape(fala)}</div>')

with st.expander("Amostra dos dados"):
    st.dataframe(
        filtrado[["review_score", "review_comment_message", "Sentimento"]].head(50),
        width="stretch", hide_index=True,
    )
