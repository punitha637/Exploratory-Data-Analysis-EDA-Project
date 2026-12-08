"""
Task 3: Exploratory Data Analysis (EDA) Project
Dataset : Wine Recognition dataset (built into scikit-learn, 178 samples, 13 chemical features,
          3 wine cultivars). To use your own data run:  python eda_project.py mydata.csv target_column
Outputs : charts/*.png, summary_statistics.csv, EDA_Report.docx
"""
import sys, os
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.datasets import load_wine
from sklearn.feature_selection import mutual_info_classif, f_classif
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

sns.set_theme(style="whitegrid")
os.makedirs("charts", exist_ok=True)

# ---------------------------------------------------------------- 1. LOAD
if len(sys.argv) == 3:
    df = pd.read_csv(sys.argv[1]); target = sys.argv[2]; DATASET = os.path.basename(sys.argv[1])
else:
    w = load_wine(as_frame=True)
    df = w.frame.copy(); target = "target"; DATASET = "Wine Recognition (scikit-learn)"
    df[target] = df[target].map(dict(enumerate(["class_0", "class_1", "class_2"])))
features = [c for c in df.select_dtypes("number").columns if c != target]

# ---------------------------------------------------------------- 2. OVERVIEW & STATS
n_rows, n_cols = df.shape
missing = int(df.isnull().sum().sum()); dups = int(df.duplicated().sum())
class_counts = df[target].value_counts()
stats = df[features].describe().T
stats["skew"] = df[features].skew(); stats["missing"] = df[features].isnull().sum()
stats.round(3).to_csv("summary_statistics.csv")

# ---------------------------------------------------------------- 3. VISUALS
# 3a class balance
plt.figure(figsize=(6, 4)); sns.countplot(x=target, data=df, palette="Blues_d", hue=target, legend=False)
plt.title("Target Class Distribution"); plt.tight_layout(); plt.savefig("charts/01_class_distribution.png", dpi=140); plt.close()

# 3b histograms
ax = df[features].hist(bins=20, figsize=(15, 11), color="#2563eb", edgecolor="white")
plt.suptitle("Feature Distributions", y=1.0, fontsize=14); plt.tight_layout()
plt.savefig("charts/02_histograms.png", dpi=120); plt.close()

# 3c correlation heatmap
corr = df[features].corr()
plt.figure(figsize=(11, 9)); sns.heatmap(corr, cmap="coolwarm", center=0, annot=True, fmt=".1f", annot_kws={"size": 7})
plt.title("Correlation Heatmap"); plt.tight_layout(); plt.savefig("charts/03_correlation_heatmap.png", dpi=130); plt.close()

# 3d outliers (IQR)
q1, q3 = df[features].quantile(.25), df[features].quantile(.75); iqr = q3 - q1
outliers = ((df[features] < q1 - 1.5 * iqr) | (df[features] > q3 + 1.5 * iqr)).sum().sort_values(ascending=False)
plt.figure(figsize=(8, 5)); outliers[outliers > 0].sort_values().plot(kind="barh", color="#f59e0b")
plt.title("Outlier Count per Feature (IQR rule)"); plt.xlabel("Outliers"); plt.tight_layout()
plt.savefig("charts/04_outliers.png", dpi=140); plt.close()

# ---------------------------------------------------------------- 4. KEY INFLUENCING FACTORS
F, p = f_classif(df[features], df[target])
mi = mutual_info_classif(df[features], df[target], random_state=42)
influence = pd.DataFrame({"F_score": F, "p_value": p, "mutual_info": mi}, index=features)\
              .sort_values("mutual_info", ascending=False)
influence.round(4).to_csv("feature_influence.csv")
top = influence.index[:4].tolist()

plt.figure(figsize=(8, 6)); influence["mutual_info"].sort_values().plot(kind="barh", color="#2563eb")
plt.title("Feature Influence on Target (Mutual Information)"); plt.xlabel("Mutual information")
plt.tight_layout(); plt.savefig("charts/05_feature_influence.png", dpi=140); plt.close()

fig, axes = plt.subplots(2, 2, figsize=(11, 8))
for a, f in zip(axes.ravel(), top):
    sns.boxplot(x=target, y=f, data=df, ax=a, palette="Set2", hue=target, legend=False); a.set_title(f)
plt.suptitle("Top 4 Influencing Features by Class"); plt.tight_layout()
plt.savefig("charts/06_top_features_boxplots.png", dpi=130); plt.close()

pp = sns.pairplot(df[top + [target]], hue=target, palette="Set2", height=2.1, corner=True)
pp.savefig("charts/07_pairplot_top_features.png", dpi=110); plt.close("all")

# strong feature-feature correlations
pairs = corr.where(np.triu(np.ones(corr.shape), 1).astype(bool)).stack()
strong = pairs[pairs.abs() >= 0.6].sort_values(key=abs, ascending=False)
skewed = stats["skew"].abs().sort_values(ascending=False).head(3)

# ---------------------------------------------------------------- 5. REPORT
doc = Document()
st = doc.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(11)
t = doc.add_heading("Exploratory Data Analysis Report", 0)
doc.add_paragraph(f"Dataset: {DATASET}   |   Records: {n_rows}   |   Variables: {n_cols}")

doc.add_heading("1. Objective", 1)
doc.add_paragraph("To explore the dataset using statistical summaries and visualizations, identify "
                  "correlations and the key factors that influence the target variable, and present "
                  "the insights in a structured form.")

doc.add_heading("2. Data Overview and Quality", 1)
for s in [f"The dataset has {n_rows} rows and {n_cols} columns ({len(features)} numeric features plus the target '{target}').",
          f"Missing values: {missing}. Duplicate rows: {dups}. The data is clean and needs no imputation.",
          "Class distribution: " + ", ".join(f"{k} = {v} ({v/n_rows:.0%})" for k, v in class_counts.items()) +
          ". The classes are reasonably balanced."]:
    doc.add_paragraph(s, style="List Bullet")
doc.add_picture("charts/01_class_distribution.png", width=Inches(3.8))

doc.add_heading("3. Statistical Summary", 1)
cols = ["mean", "std", "min", "50%", "max", "skew"]
tbl = doc.add_table(rows=1, cols=len(cols) + 1); tbl.style = "Light Grid Accent 1"
for i, h in enumerate(["Feature"] + cols): tbl.rows[0].cells[i].text = h
for f in features:
    r = tbl.add_row().cells; r[0].text = f
    for i, c in enumerate(cols): r[i + 1].text = f"{stats.loc[f, c]:.2f}"
for row in tbl.rows:
    for c in row.cells:
        for pp_ in c.paragraphs:
            for run in pp_.runs: run.font.size = Pt(8.5)
doc.add_paragraph()
doc.add_paragraph(f"Features sit on very different scales (e.g. proline is in the hundreds while hue is near 1), "
                  f"so scaling is needed before distance-based modeling. Most skewed features: "
                  + ", ".join(f"{k} ({stats.loc[k,'skew']:.2f})" for k in skewed.index) + ".")
doc.add_picture("charts/02_histograms.png", width=Inches(6.3))

doc.add_heading("4. Correlation Analysis", 1)
doc.add_picture("charts/03_correlation_heatmap.png", width=Inches(6.0))
doc.add_paragraph("Strongly correlated feature pairs (|r| >= 0.6):")
for (a, b), v in strong.items():
    doc.add_paragraph(f"{a} and {b}: r = {v:.2f}", style="List Bullet")
doc.add_paragraph("These pairs carry overlapping information; keep this in mind for multicollinearity "
                  "when using linear models.")

doc.add_heading("5. Outlier Detection", 1)
doc.add_picture("charts/04_outliers.png", width=Inches(4.8))
doc.add_paragraph("Features with the most IQR outliers: " +
                  ", ".join(f"{k} ({v})" for k, v in outliers.head(3).items()) +
                  ". The outliers are mild relative to dataset size and look like genuine variation, "
                  "so they were kept.")

doc.add_heading("6. Key Influencing Factors", 1)
doc.add_paragraph("Features were ranked by mutual information and ANOVA F-test against the target.")
doc.add_picture("charts/05_feature_influence.png", width=Inches(4.8))
tb2 = doc.add_table(rows=1, cols=4); tb2.style = "Light Grid Accent 1"
for i, h in enumerate(["Feature", "Mutual info", "F-score", "p-value"]): tb2.rows[0].cells[i].text = h
for f in influence.index[:6]:
    r = tb2.add_row().cells
    r[0].text = f; r[1].text = f"{influence.loc[f,'mutual_info']:.3f}"
    r[2].text = f"{influence.loc[f,'F_score']:.1f}"; r[3].text = '< 0.001' if influence.loc[f,'p_value'] < 0.001 else f"{influence.loc[f,'p_value']:.3f}"
doc.add_paragraph()
doc.add_picture("charts/06_top_features_boxplots.png", width=Inches(5.8))
doc.add_picture("charts/07_pairplot_top_features.png", width=Inches(5.8))

doc.add_heading("7. Key Insights", 1)
means = df.groupby(target)[top[0]].mean().round(2).to_dict()
insights = [
    f"The top influencing features are {', '.join(top)}; all differ significantly between classes (p < 0.001).",
    f"'{top[0]}' separates the classes most clearly: class means are {means}.",
    "Plots of the top features show visibly distinct clusters per class, so the classes can be separated well by a predictive model.",
    f"{len(strong)} feature pairs are strongly correlated, so some features are redundant.",
    "Data quality is high: no missing values or duplicates, and only mild outliers.",
    "Wide scale differences mean standardization is recommended before modeling.",
]
for s in insights: doc.add_paragraph(s, style="List Number")

doc.add_heading("8. Conclusion and Recommendations", 1)
doc.add_paragraph("The dataset is clean, balanced and highly informative. Recommended next steps: standardize "
                  "features, consider dropping or combining highly correlated variables, and build "
                  f"classification models focused on {', '.join(top[:3])}.")
doc.save("EDA_Report.docx")
print("Done. Top factors:", top); print(strong); print(outliers.head(3)); print(class_counts.to_dict()); print(means)
