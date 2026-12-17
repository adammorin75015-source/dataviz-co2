"""Exercice DataViz : une même donnée, plusieurs interprétations (émissions de CO2, OWID).

Usage : python analyse_co2.py   -> génère les figures dans figures/
"""
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).parent
FIG = ROOT / "figures"
FIG.mkdir(exist_ok=True)
URL = "https://raw.githubusercontent.com/owid/co2-data/master/owid-co2-data.csv"
LOCAL = ROOT / "data" / "owid-co2-data.csv"
SOURCE = "Source : Our World in Data / Global Carbon Project (co2-data). CO2 fossile + ciment, hors usage des sols."

df = pd.read_csv(LOCAL if LOCAL.exists() else URL)
world = df[df.country == "World"].set_index("year")
# Pays seulement : les agrégats (continents, groupes de revenu, "World") n'ont pas de code ISO.
pays = df[df.iso_code.notna() & ~df.iso_code.str.startswith("OWID", na=False)]
YEAR = int(pays.dropna(subset=["co2"]).year.max())
last = pays[pays.year == YEAR].copy()
assert last.country.nunique() > 150, "filtre pays trop strict"
assert "World" not in set(last.country)

top_total = last.nlargest(10, "co2")
# Seuil de population : sans lui, le classement par habitant est dominé par des micro-États.
top_pc = last[last.population >= 1e6].nlargest(10, "co2_per_capita")

plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})

# --- Figure 1 (naïve) : émissions totales, axe tronqué, palette arc-en-ciel ---------------
fig, ax = plt.subplots(figsize=(9, 4.5))
ax.bar(top_total.country, top_total.co2, color=plt.cm.jet(range(0, 256, 26)))
ax.set_ylim(top_total.co2.min() * 0.8, None)  # axe tronqué : volontairement trompeur
ax.set_title(f"Top 10 des pollueurs ({YEAR})")
ax.tick_params(axis="x", rotation=45)
fig.tight_layout()
fig.savefig(FIG / "1_naif_total.png", dpi=150)

# --- Figure 2 (naïve) : mêmes données, indicateur par habitant ---------------------------
fig, ax = plt.subplots(figsize=(9, 4.5))
ax.bar(top_pc.country, top_pc.co2_per_capita, color=plt.cm.jet(range(0, 256, 26)))
ax.set_title(f"Top 10 des pollueurs ({YEAR})")
ax.tick_params(axis="x", rotation=45)
fig.tight_layout()
fig.savefig(FIG / "2_naif_par_habitant.png", dpi=150)

# --- Figure 3 : effet de l'échelle et de la période (même série, 3 lectures) ------------
FOCUS = {"China": "#d95f02", "United States": "#1b9e77", "India": "#7570b3", "Germany": "#666666"}
FR = {"China": "Chine", "United States": "États-Unis", "India": "Inde", "Germany": "Allemagne"}
ts = pays[pays.country.isin(FOCUS)].pivot(index="year", columns="country", values="co2")
fig, axes = plt.subplots(1, 3, figsize=(15, 4.2))
for ax, (titre, data, log) in zip(axes, [
    ("A. Depuis 2000, échelle linéaire", ts.loc[2000:], False),
    ("B. Depuis 1850, échelle linéaire", ts.loc[1850:], False),
    ("C. Depuis 1850, échelle logarithmique", ts.loc[1850:], True),
]):
    for c, col in FOCUS.items():
        s = data[c].dropna()
        ax.plot(s.index, s.values, color=col, lw=1.8)
        ax.annotate(FR[c], (s.index[-1], s.values[-1]), xytext=(4, 0), textcoords="offset points",
                    color=col, va="center", fontsize=9)
    if log:
        ax.set_yscale("log")
        ax.set_ylim(10, 3e4)  # sous 10 Mt : bruit des premières années, illisible
    else:
        ax.set_ylim(0, None)
    ax.set_title(titre, loc="left", fontsize=10)
    ax.set_ylabel("Mt CO2 / an")
    debut = data.index.min()
    ax.set_xlim(debut, YEAR)
    ax.set_xticks(range(debut, YEAR + 1, 5 if debut == 2000 else 50))
    ax.spines["right"].set_visible(False)
    ax.margins(x=0)
fig.suptitle("La même série raconte trois histoires selon la période et l'échelle", x=0.01, ha="left", weight="bold")
fig.text(0.01, -0.02, SOURCE, fontsize=8, color="grey")
fig.tight_layout()
fig.savefig(FIG / "3_echelles_periodes.png", dpi=150, bbox_inches="tight")

# --- Figure 4 (améliorée) : trois indicateurs alignés pour les mêmes pays ---------------
sel = top_total.sort_values("co2").copy()
sel["part_annuelle"] = 100 * sel.co2 / world.loc[YEAR, "co2"]
sel["part_cumulee"] = 100 * sel.cumulative_co2 / world.loc[YEAR, "cumulative_co2"]
wpc = world.loc[YEAR, "co2_per_capita"]
assert abs(sel.part_annuelle.sum() - 100 * top_total.co2.sum() / world.loc[YEAR, "co2"]) < 1e-9
noms = sel.country.replace({"China": "Chine", "United States": "États-Unis", "India": "Inde",
                            "Russia": "Russie", "Japan": "Japon", "Iran": "Iran",
                            "Saudi Arabia": "Arabie saoudite", "Indonesia": "Indonésie",
                            "Germany": "Allemagne", "South Korea": "Corée du Sud", "Canada": "Canada",
                            "Mexico": "Mexique", "Brazil": "Brésil", "Turkey": "Turquie"})
panneaux = [
    ("Part des émissions mondiales\nannuelles " + str(YEAR) + " (%)", "part_annuelle", "{:.0f} %"),
    ("Part des émissions cumulées\n1750-" + str(YEAR) + " (%)", "part_cumulee", "{:.0f} %"),
    ("Émissions par habitant\n" + str(YEAR) + " (t CO2 / hab.)", "co2_per_capita", "{:.1f} t"),
]
fig, axes = plt.subplots(1, 3, figsize=(13, 5), sharey=True)
y = range(len(sel))
for ax, (titre, col, fmt) in zip(axes, panneaux):
    v = sel[col].values
    ax.hlines(y, 0, v, color="#bbbbbb", lw=1)
    ax.plot(v, y, "o", color="#1b6f9e", ms=7)
    for yi, vi in zip(y, v):
        ax.annotate(fmt.format(vi), (vi, yi), xytext=(0, 9), textcoords="offset points", ha="center", fontsize=8.5)
    ax.set_xlim(0, v.max() * 1.25)
    ax.set_title(titre, loc="left", fontsize=10)
    ax.xaxis.set_visible(False)
    ax.spines["bottom"].set_visible(False)
axes[0].set_yticks(list(y), noms)
axes[2].axvline(wpc, color="#d95f02", ls="--", lw=1)
axes[2].annotate(f"moyenne mondiale\n{wpc:.1f} t", (wpc, -0.6), xytext=(4, 0),
                 textcoords="offset points", color="#d95f02", fontsize=8.5, va="top", annotation_clip=False)
fig.suptitle(f"La Chine émet le plus aujourd'hui, les États-Unis ont le plus émis dans l'histoire,\n"
             f"et l'Inde, 3e émetteur, reste sous la moyenne mondiale par habitant "
             f"(10 premiers émetteurs {YEAR})", x=0.01, ha="left", weight="bold")
fig.text(0.01, -0.02, SOURCE + " Pays triés par émissions totales annuelles.", fontsize=8, color="grey")
fig.tight_layout()
fig.savefig(FIG / "4_amelioree.png", dpi=150, bbox_inches="tight")

# Chiffres repris dans le README
print(f"Année : {YEAR}")
print(sel[["country", "co2", "part_annuelle", "part_cumulee", "co2_per_capita"]].round(1).iloc[::-1].to_string(index=False))
print("\nTop 10 par habitant (pop >= 1 M) :")
print(top_pc[["country", "co2_per_capita", "co2", "population"]].round(1).to_string(index=False))
print(f"\nMoyenne mondiale par habitant : {wpc:.2f} t")
