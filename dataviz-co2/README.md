# Une même donnée, plusieurs interprétations : les émissions de CO₂ (2026)

## Partie 1 – Deux visualisations, deux conclusions

**Version A – Émissions totales.** Le premier graphique classe les 10 pays qui émettent le plus de CO₂ en volume en 2025. La lecture est immédiate : la Chine domine très largement (12 400 Mt, environ 32 % du total mondial), devant les États-Unis et l'Inde, et les autres pays paraissent négligeables. Le graphique est construit volontairement mal : l'axe des ordonnées ne part pas de zéro, ce qui écrase l'Allemagne et la Corée du Sud, et la palette arc-en-ciel ne code rien.

![Version naïve, émissions totales](figures/1_naif_total.png)

**Version B – Émissions par habitant.** Le second graphique porte exactement le même titre, « Top 10 des pollueurs », et utilise la même source pour la même année, mais il classe les pays par émissions par habitant (parmi les pays de plus d'un million d'habitants). Le Qatar arrive en tête (31,5 t/hab.), devant Bahreïn, le Koweït et les Émirats. La Chine et l'Inde ont disparu du classement, et les États-Unis n'arrivent que 9ᵉ. Aucun des deux graphiques n'est faux : le total répond à « où agir pour réduire le plus de tonnes ? », le par habitant à « quel mode de vie émet le plus ? ». Le problème vient du titre, qui ne dit pas quelle question est posée.

![Version naïve, émissions par habitant](figures/2_naif_par_habitant.png)

**Influence de la période.** Sur la même série (Chine, États-Unis, Inde, Allemagne), commencer en 2000 donne l'impression que la Chine est seule responsable, car sa courbe explose pendant que celle des États-Unis baisse. Commencer en 1850 montre au contraire que les États-Unis émettent massivement depuis plus d'un siècle, alors que la Chine ne décolle qu'après 2000. L'indicateur cumulé le confirme : depuis 1750, les États-Unis ont émis 23 % du CO₂ historique, contre 16 % pour la Chine.

**Influence de l'échelle.** En échelle logarithmique, une pente constante correspond à une croissance exponentielle : la montée de l'Inde devient visible alors qu'elle est écrasée en échelle linéaire. Mais l'écart entre la Chine (12 400 Mt) et l'Allemagne (570 Mt) paraît alors bien plus petit qu'il ne l'est. Une échelle log non signalée minimise les écarts absolus.

![Même série, trois lectures](figures/3_echelles_periodes.png)

**Limites et risques de mauvaise interprétation.** Les données mesurent des émissions **territoriales** : le CO₂ est compté là où il est émis, pas là où les biens sont consommés, alors qu'une partie des émissions chinoises sert à fabriquer des produits consommés en Europe et aux États-Unis. La variable retenue exclut le changement d'usage des sols, ce qui sous-estime des pays qui déforestent comme le Brésil ou l'Indonésie. La valeur 2025 du Global Carbon Project est une estimation provisoire, révisée l'année suivante. Le classement par habitant dépend du seuil de population choisi : sans seuil, il est dominé par des micro-États. Enfin, le jeu de données ne fournit aucun intervalle d'incertitude par pays, alors que les inventaires de certains pays sont moins fiables que ceux de l'OCDE.

## Partie 2 – Exercice pratique : version améliorée et tableau de bord interactif

### Question d'analyse

> Quels pays contribuent le plus aux émissions de CO₂, et comment notre interprétation change-t-elle selon les indicateurs et les représentations graphiques utilisés ?

### Origine des données

Les données sont **réelles** et proviennent du dépôt [owid/co2-data](https://github.com/owid/co2-data) d'Our World in Data, qui reprend les chiffres du Global Carbon Project. Une ligne correspond à un couple (pays, année), avec la population, les émissions annuelles (`co2`), les émissions par habitant (`co2_per_capita`) et les émissions cumulées depuis 1750 (`cumulative_co2`). La dernière année disponible est 2025. Seuls les **pays** sont conservés : les agrégats (World, continents, Union européenne, groupes de revenu) n'ont pas de code ISO et sont exclus, sinon « Asia » ou « High-income countries » apparaîtraient dans les classements. Le fichier CSV (15 Mo) n'est pas versionné : l'application le télécharge directement depuis GitHub s'il n'est pas présent dans `data/`.

### Règles GoldenViz appliquées dans la version améliorée

| Règle | Où elle est appliquée |
|---|---|
| **1 — Titre clair** | Les versions naïves s'appellent « Top 10 des pollueurs » sans préciser l'indicateur. La version améliorée annonce sa conclusion, l'indicateur, l'année et le périmètre |
| **3 — Clarté des unités et de l'échelle** | Chaque panneau affiche son unité (%, t CO₂/hab., Mt CO₂/an) ; l'échelle logarithmique est signalée dans le titre de la courbe |
| **5 — Contexte d'annotation** | La moyenne mondiale (4,7 t/hab.) est tracée comme repère dans le panneau par habitant |
| **8 — Accessibilité des couleurs** | La palette arc-en-ciel disparaît : une seule couleur pour les données, une couleur distincte pour le repère |
| **9 — Étiquetage direct** | La valeur est écrite à côté de chaque point, et le nom de chaque pays au bout de sa courbe, sans légende séparée |
| **10 — Éviter le chartjunk** | Axe des abscisses supprimé dans le graphique en points (redondant avec les valeurs écrites), pas de couleur décorative |
| **12 — Trier les barres catégorielles** | Les pays sont triés par émissions totales, dans le même ordre dans les trois panneaux |
| **17 — Échelle appropriée** | Tous les axes partent de zéro (`rangemode="tozero"`), contrairement à la version A tronquée |
| **18 — Type de graphique** | Série temporelle → courbes ; comparaison de catégories → graphique en points horizontal, où les noms de pays restent lisibles à plat |
| **24 — Cohérence des couleurs catégorielles** | Un pays garde la même couleur sur la courbe quel que soit le filtre ; la couleur d'accent sert uniquement aux données |

La règle **6 — Représentation de l'incertitude** n'a pas pu être appliquée : les données ne fournissent pas d'intervalle par pays. Cette limite est indiquée dans la page.

### Format de la page

Comme pour le dossier sur les prénoms, la page est construite comme un **dossier éditorial** plutôt qu'un tableau de bord classique : grand titre, chiffres clés affichés comme des statistiques de presse, puis une progression en trois temps. On montre d'abord le piège (les deux versions naïves côte à côte, signalées par une étiquette « Version naïve »), puis l'effet de la période et de l'échelle (texte à côté du graphique), et enfin la lecture honnête en pleine largeur. Une citation en exergue met en avant le résultat marquant. Pas d'emoji ni d'icônes décoratives.

### Visualisations

- **Deux classements naïfs** : émissions totales et émissions par habitant, avec le même titre trompeur
- **Courbes d'évolution** : émissions annuelles des pays choisis, sur la période choisie, en échelle linéaire ou logarithmique
- **Trois indicateurs côte à côte** (version améliorée) : part des émissions mondiales annuelles, part des émissions cumulées depuis 1750 et émissions par habitant, pour les mêmes pays dans le même ordre

**Interactivité** : année des classements, nombre de pays, seuil de population pour le classement par habitant, sélection des pays à comparer, période des courbes, bascule échelle linéaire/logarithmique.

![Version améliorée](figures/4_amelioree.png)

### Résultat mis en évidence

« Qui émet le plus » n'a pas de réponse unique. En volume actuel, c'est la **Chine** (32 % des émissions mondiales en 2025). En responsabilité historique, ce sont les **États-Unis** (23 % du CO₂ émis depuis 1750, contre 16 % pour la Chine), qui émettent aussi 14,5 t par habitant, soit trois fois la moyenne mondiale. Par habitant, ce sont les pays pétroliers du Golfe. L'**Inde**, 3ᵉ émetteur en volume, reste sous la moyenne mondiale avec 2,2 t par habitant, et l'**Allemagne**, qui ne pèse que 1 % aujourd'hui, représente 5 % du cumul historique. Une visualisation honnête doit dire quel indicateur elle montre, ou en montrer plusieurs.

### Lancer le projet

```bash
pip install -r requirements.txt
streamlit run app.py
```

Pour régénérer les figures statiques du README : `python analyse_co2.py`.

### Fichiers

- `app.py` — code du dashboard
- `analyse_co2.py` — génération des figures statiques (versions naïves, échelles, version améliorée)
- `figures/` — figures utilisées dans ce README
- `requirements.txt` — dépendances
- `dashboard.png` — capture d'écran du rendu
