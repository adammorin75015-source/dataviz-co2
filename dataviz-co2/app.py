from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st
from plotly.subplots import make_subplots

st.set_page_config(page_title="Qui émet le plus de CO₂ ?", layout="wide")

SURFACE_100, SURFACE_200 = "#F7F4EC", "#EFEADC"
INK, INK_MUTED, BORDER = "#000000", "#2D2924", "#D8D2BF"
ACCENT, ACCENT_2 = "#2F3E72", "#B5482A"
PALETTE = [ACCENT, ACCENT_2, "#C9A227", "#7A6C53", "#4A8C6F", "#8E5A9B"]

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap');
html, body, .stMarkdown, p, label {{ font-family: 'Inter', -apple-system, sans-serif !important; color: {INK}; }}
[data-testid="stIconMaterial"] {{ font-family: 'Material Symbols Rounded' !important; }}
.stApp {{ background: {SURFACE_100}; }}
[data-testid="stSidebar"] {{ background: {SURFACE_200}; border-right: 1px solid {BORDER}; }}
[data-testid="stHeader"] {{ background: {SURFACE_100} !important; }}
#MainMenu, footer, [data-testid="stAppDeployButton"] {{ visibility: hidden; }}
[data-testid="stHeader"] svg, [data-testid="collapsedControl"] svg, [data-testid="stSidebarCollapsedControl"] svg {{ fill: {INK} !important; }}
[data-testid="collapsedControl"], [data-testid="stSidebarCollapsedControl"] {{ visibility: visible !important; opacity: 1 !important; }}
.kicker {{ font-weight: 600; letter-spacing: 2px; text-transform: uppercase; font-size: .78rem; color: {ACCENT}; margin-bottom: .4rem; }}
.headline {{ font-weight: 700; font-size: 3.2rem; line-height: 1.08; letter-spacing: -0.02em; color: {INK}; margin: 0 0 .9rem 0; max-width: 16ch; }}
.lede {{ font-size: 1.15rem; line-height: 1.55; color: {INK_MUTED}; max-width: 62ch; margin-bottom: 1.6rem; }}
.statrow {{ display: flex; gap: 2.8rem; border-top: 1px solid {INK}; padding-top: .9rem; margin-bottom: 2.6rem; flex-wrap: wrap; }}
.stat-num {{ font-weight: 700; font-size: 2.2rem; line-height: 1; color: {INK}; }}
.stat-label {{ font-size: .78rem; font-weight: 600; letter-spacing: 1px; text-transform: uppercase; color: {INK_MUTED}; margin-top: .3rem; }}
.section-title {{ font-weight: 600; font-size: 1.7rem; letter-spacing: -0.01em; margin: 2.6rem 0 .5rem 0; }}
.section-text {{ font-size: 1.02rem; line-height: 1.6; color: {INK_MUTED}; }}
.pullquote {{ font-weight: 400; font-size: 1.4rem; line-height: 1.45; border-left: 3px solid {ACCENT}; padding: .2rem 0 .2rem 1.4rem; margin: 2.2rem 0; color: {INK}; }}
.note {{ font-size: .85rem; color: {INK_MUTED}; border-top: 1px solid {BORDER}; padding-top: .8rem; margin-top: 3rem; }}
.tag {{ display: inline-block; font-size: .72rem; font-weight: 600; letter-spacing: 1px; text-transform: uppercase; padding: .1rem .5rem; border: 1px solid {ACCENT_2}; color: {ACCENT_2}; margin-bottom: .3rem; }}
[data-testid="stPlotlyChart"] {{ border-top: 1px solid {INK}; padding-top: .6rem; }}
/* Le trait + la marge font dépasser chaque graphique de son conteneur, qui devient une zone de défilement
   et capture la molette : on laisse déborder pour que la page défile normalement. */
[data-testid="stElementContainer"]:has([data-testid="stPlotlyChart"]) {{ overflow: visible !important; }}
</style>""", unsafe_allow_html=True)

pio.templates["identite"] = go.layout.Template(layout=dict(
    paper_bgcolor=SURFACE_100, plot_bgcolor=SURFACE_100,
    font=dict(family="Inter, sans-serif", color=INK, size=13),
    title=dict(font=dict(family="Inter, sans-serif", size=19, color=INK, weight=600)),
    xaxis=dict(gridcolor=BORDER, zerolinecolor=BORDER),
    yaxis=dict(gridcolor=BORDER, zerolinecolor=BORDER),
    colorway=PALETTE,
    hoverlabel=dict(bgcolor=SURFACE_100, bordercolor=INK, font_family="Inter")))
px.defaults.template = "identite"

FORCE_COLORS = dict(
    paper_bgcolor=SURFACE_100, plot_bgcolor=SURFACE_100,
    font=dict(family="Inter, sans-serif", color=INK, size=13),
    title_font=dict(family="Inter, sans-serif", size=19, color=INK),
    legend=dict(font=dict(color=INK)),
)


def force(fig):
    fig.update_layout(**FORCE_COLORS)
    fig.update_xaxes(color=INK, gridcolor=BORDER, zerolinecolor=BORDER, linecolor=BORDER)
    fig.update_yaxes(color=INK, gridcolor=BORDER, zerolinecolor=BORDER, linecolor=BORDER)
    return fig


NOMS_FR = {"China": "Chine", "United States": "États-Unis", "India": "Inde", "Russia": "Russie",
           "Japan": "Japon", "Germany": "Allemagne", "Iran": "Iran", "Indonesia": "Indonésie",
           "Saudi Arabia": "Arabie saoudite", "South Korea": "Corée du Sud", "Canada": "Canada",
           "Mexico": "Mexique", "Brazil": "Brésil", "Turkey": "Turquie", "Australia": "Australie",
           "United Kingdom": "Royaume-Uni", "France": "France", "Italy": "Italie", "Poland": "Pologne",
           "South Africa": "Afrique du Sud", "Qatar": "Qatar", "Kuwait": "Koweït", "Bahrain": "Bahreïn",
           "United Arab Emirates": "Émirats arabes unis", "Oman": "Oman", "Kazakhstan": "Kazakhstan",
           "Trinidad and Tobago": "Trinité-et-Tobago", "Vietnam": "Viêt Nam", "Thailand": "Thaïlande",
           "Malaysia": "Malaisie", "Egypt": "Égypte", "Spain": "Espagne", "Taiwan": "Taïwan"}
URL = "https://raw.githubusercontent.com/owid/co2-data/master/owid-co2-data.csv"
LOCAL = Path(__file__).parent / "data" / "owid-co2-data.csv"


@st.cache_data
def load_data():
    df = pd.read_csv(LOCAL if LOCAL.exists() else URL,
                     usecols=["country", "year", "iso_code", "population", "co2", "co2_per_capita", "cumulative_co2"])
    world = df[df["country"] == "World"].set_index("year")
    # Pays seulement : les agrégats (continents, groupes de revenu, World) n'ont pas de code ISO.
    pays = df[df["iso_code"].notna() & ~df["iso_code"].str.startswith("OWID", na=False)].copy()
    pays["pays"] = pays["country"].map(NOMS_FR).fillna(pays["country"])
    return pays, world


pays, world = load_data()
DERNIERE = int(pays.dropna(subset=["co2"])["year"].max())

st.sidebar.markdown("**Filtres**")
annee = st.sidebar.slider("Année des classements", 1990, DERNIERE, DERNIERE)
n_top = st.sidebar.slider("Nombre de pays", 5, 20, 10)
seuil = st.sidebar.selectbox("Population minimale (classement par habitant)", [0, 1_000_000, 10_000_000],
                             index=1, format_func=lambda v: "Aucune" if v == 0 else f"{v // 1_000_000} million(s)")
choix = st.sidebar.multiselect("Pays à comparer dans le temps", sorted(pays["pays"].unique()),
                               default=["Chine", "États-Unis", "Inde", "Allemagne"])
periode = st.sidebar.slider("Période des courbes", 1850, DERNIERE, (1850, DERNIERE))
log = st.sidebar.checkbox("Échelle logarithmique", value=False)
st.sidebar.caption("Source : Our World in Data / Global Carbon Project. CO₂ fossile et ciment, hors usage des sols.")

d = pays[pays["year"] == annee].dropna(subset=["co2"])
if d.empty:
    st.warning("Aucune donnée pour cette année.")
    st.stop()

w = world.loc[annee]
top_total = d.nlargest(n_top, "co2").copy()
top_pc = d[d["population"] >= seuil].nlargest(n_top, "co2_per_capita")
top_total["part_annuelle"] = 100 * top_total["co2"] / w["co2"]
top_total["part_cumulee"] = 100 * top_total["cumulative_co2"] / w["cumulative_co2"]
chine = top_total.set_index("country")

st.markdown(f"""
<div class="kicker">Dossier — Climat</div>
<div class="headline">Qui émet le plus de CO₂ ?</div>
<div class="lede">La réponse dépend de la question posée. En volume, en cumul historique ou par habitant,
les mêmes données désignent des pays différents. Ce dossier montre comment l'indicateur, l'échelle et la période
choisis changent la conclusion, puis propose une lecture qui ne cache aucun des trois.</div>
<div class="statrow">
  <div><div class="stat-num">{top_total.iloc[0]['pays']}</div><div class="stat-label">Premier émetteur en volume</div></div>
  <div><div class="stat-num">{top_pc.iloc[0]['pays']}</div><div class="stat-label">Premier émetteur par habitant</div></div>
  <div><div class="stat-num">{w['co2_per_capita']:.1f} t</div><div class="stat-label">Moyenne mondiale par habitant</div></div>
</div>""", unsafe_allow_html=True)

# --- Partie 1 : deux graphiques volontairement naïfs, même titre, deux coupables ---------
st.markdown('<div class="section-title">Même titre, deux coupables</div>', unsafe_allow_html=True)
st.markdown('<div class="section-text">Les deux graphiques ci-dessous portent le même titre et utilisent la même '
            'source pour la même année. Le premier classe les pays par émissions totales, le second par émissions par '
            'habitant. Ils sont construits <b>volontairement mal</b> (axe tronqué, palette arc-en-ciel, pas d\'unité) '
            'pour montrer à quel point la conclusion dépend de l\'indicateur.</div>', unsafe_allow_html=True)
c1, c2 = st.columns(2)
for col, data, var in [(c1, top_total, "co2"), (c2, top_pc, "co2_per_capita")]:
    with col:
        st.markdown('<div class="tag">Version naïve</div>', unsafe_allow_html=True)
        fig = px.bar(data, x="country", y=var, color="country", title=f"Top {n_top} des pollueurs ({annee})",
                     color_discrete_sequence=px.colors.sequential.Rainbow, template="identite")
        if var == "co2":  # axe tronqué : volontairement trompeur
            fig.update_yaxes(range=[data[var].min() * 0.8, data[var].max() * 1.05])
        fig.update_layout(showlegend=False, xaxis_title=None, yaxis_title=None, height=380, margin=dict(t=50))
        force(fig)
        st.plotly_chart(fig, use_container_width=True, theme=None)

# --- Partie 2 : période et échelle ----------------------------------------------------
c1, c2 = st.columns([1, 2])
with c1:
    st.markdown('<div class="section-title">La période et l\'échelle écrivent le récit</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-text">Depuis 2000, la Chine semble seule responsable. Depuis 1850, les '
                'États-Unis émettent massivement depuis plus d\'un siècle. En échelle logarithmique, on lit des '
                '<b>taux de croissance</b> : la montée de l\'Inde devient visible, mais les écarts absolus '
                'paraissent bien plus petits qu\'ils ne le sont. Changez la période et l\'échelle dans la barre '
                'latérale.</div>', unsafe_allow_html=True)
with c2:
    if choix:
        ts = pays[pays["pays"].isin(choix) & pays["year"].between(*periode)].dropna(subset=["co2"])
        couleurs = {p: PALETTE[i % len(PALETTE)] for i, p in enumerate(choix)}
        fig = px.line(ts, x="year", y="co2", color="pays", color_discrete_map=couleurs, log_y=log,
                      title=f"Émissions annuelles de CO₂, {periode[0]}-{periode[1]}"
                            + (" (échelle logarithmique)" if log else ""), template="identite")
        for p in choix:  # étiquetage direct en bout de courbe
            s = ts[ts["pays"] == p]
            if not s.empty:
                fig.add_annotation(x=s["year"].iloc[-1], y=s["co2"].iloc[-1], text=p, showarrow=False,
                                   xanchor="left", xshift=6, font=dict(color=couleurs[p]))
        fig.update_xaxes(range=[periode[0], periode[1]])
        if not log:
            fig.update_yaxes(rangemode="tozero")
        fig.update_layout(showlegend=False, yaxis_title="Mt CO₂ / an", xaxis_title=None, height=440,
                          margin=dict(t=50, r=110))
        force(fig)
        st.plotly_chart(fig, use_container_width=True, theme=None)
    else:
        st.info("Choisis au moins un pays dans la barre latérale.")

us = top_total[top_total["country"] == "United States"]
cn = top_total[top_total["country"] == "China"]
if not us.empty and not cn.empty:
    st.markdown(f'<div class="pullquote">En {annee}, la Chine émet {cn["part_annuelle"].iloc[0]:.0f} % du CO₂ mondial. '
                f'Mais depuis 1750, ce sont les États-Unis qui en ont émis le plus : {us["part_cumulee"].iloc[0]:.0f} % '
                f'du total historique, contre {cn["part_cumulee"].iloc[0]:.0f} % pour la Chine.</div>',
                unsafe_allow_html=True)

# --- Partie 3 : version améliorée, trois indicateurs alignés ---------------------------
st.markdown('<div class="section-title">Une lecture honnête : trois indicateurs côte à côte</div>', unsafe_allow_html=True)
st.markdown(f'<div class="section-text">Mêmes {n_top} pays (les premiers émetteurs en volume), même ordre, trois '
            'questions différentes. Tous les axes partent de zéro, chaque valeur est écrite à côté de son point et la '
            'moyenne mondiale sert de repère pour les émissions par habitant.</div>', unsafe_allow_html=True)
sel = top_total.sort_values("co2")
panneaux = [("part_annuelle", f"Part des émissions<br>mondiales {annee} (%)", "{:.0f} %"),
            ("part_cumulee", f"Part des émissions<br>cumulées 1750-{annee} (%)", "{:.0f} %"),
            ("co2_per_capita", f"Émissions par habitant<br>{annee} (t CO₂)", "{:.1f} t")]
fig = make_subplots(rows=1, cols=3, shared_yaxes=True, horizontal_spacing=0.06,
                    subplot_titles=[t for _, t, _ in panneaux])
for i, (var, _, fmt) in enumerate(panneaux, start=1):
    for _, r in sel.iterrows():
        fig.add_shape(type="line", x0=0, x1=r[var], y0=r["pays"], y1=r["pays"],
                      line=dict(color=BORDER, width=1.5), row=1, col=i)
    fig.add_trace(go.Scatter(x=sel[var], y=sel["pays"], mode="markers+text", marker=dict(color=ACCENT, size=11),
                             text=[fmt.format(v) for v in sel[var]], textposition="middle right",
                             hovertemplate="%{y} : %{text}<extra></extra>"), row=1, col=i)
    fig.update_xaxes(range=[0, sel[var].max() * 1.3], showticklabels=False, showgrid=False, row=1, col=i)
fig.add_vline(x=w["co2_per_capita"], line_dash="dash", line_color=ACCENT_2, row=1, col=3,
              annotation_text=f"moyenne mondiale {w['co2_per_capita']:.1f} t", annotation_position="bottom right",
              annotation_font_color=ACCENT_2)
fig.update_layout(showlegend=False, height=60 + 42 * len(sel), margin=dict(t=70, l=130))
force(fig)
st.plotly_chart(fig, use_container_width=True, theme=None)

with st.expander("Limites et risques de mauvaise interprétation"):
    st.markdown("""
- **Émissions territoriales** : le CO₂ est compté là où il est émis, pas là où les biens sont consommés. Une partie des émissions chinoises sert la consommation européenne et américaine.
- **Hors usage des sols** : exclure la déforestation sous-estime des pays comme le Brésil ou l'Indonésie.
- **Dernière année provisoire** : la valeur la plus récente du Global Carbon Project est une estimation, révisée l'année suivante.
- **Seuil de population** : le classement par habitant dépend du seuil choisi. Sans seuil, il est dominé par des micro-États.
- **Pas d'incertitude** : le jeu de données ne donne pas d'intervalle par pays. Les inventaires sont plus incertains pour certains pays.
""")

with st.expander("Détail des données"):
    st.dataframe(top_total[["pays", "co2", "part_annuelle", "part_cumulee", "co2_per_capita", "population"]]
                 .rename(columns={"co2": "CO₂ (Mt)", "part_annuelle": "Part annuelle (%)",
                                  "part_cumulee": "Part cumulée (%)", "co2_per_capita": "t / habitant",
                                  "population": "Population"}).round(1),
                 use_container_width=True, hide_index=True)

st.markdown('<div class="note">Source : Our World in Data, co2-data (Global Carbon Project). CO₂ fossile et ciment, '
            'hors changement d\'usage des sols. Agrégats régionaux exclus — voir README.</div>', unsafe_allow_html=True)
