# Exploratory Data Analysis (EDA) Project

An automated Exploratory Data Analysis CLI script in Python that computes descriptive statistics, ranks feature importance against a classification target, generates seven matplotlib/seaborn visualizations, and compiles a structured Word report (`EDA_Report.docx`).

By default, it runs on scikit-learn's built-in **Wine Recognition** dataset (178 samples, 13 numeric chemical features, 3 cultivar classes), and it also accepts any custom CSV file and target column from the command line.

## Features

- **Data Overview & Quality Checks**: Computes row/column counts, missing values, duplicate rows, and target class distribution.
- **Descriptive Statistics (`summary_statistics.csv`)**: Exports `count`, `mean`, `std`, `min`, `25%`, `50%`, `75%`, `max`, `skew`, and `missing` for all numeric features.
- **Feature Influence Analysis (`feature_influence.csv`)**: Ranks numeric features against the target variable using ANOVA F-test (`f_classif`) and mutual information (`mutual_info_classif`).
- **Visualization Suite (`charts/`)**:
  - `01_class_distribution.png` — Target class count plot
  - `02_histograms.png` — 20-bin histograms across all numeric features
  - `03_correlation_heatmap.png` — Annotated Pearson correlation matrix
  - `04_outliers.png` — IQR outlier counts (`Q1 - 1.5 * IQR` / `Q3 + 1.5 * IQR`) per feature
  - `05_feature_influence.png` — Mutual information ranking bar chart
  - `06_top_features_boxplots.png` — Class-wise boxplots for the top 4 influencing features
  - `07_pairplot_top_features.png` — Pairplot of the top 4 influencing features by class
- **Automated Word Report (`EDA_Report.docx`)**: Generates an 8-section `.docx` report (Objective, Data Overview and Quality, Statistical Summary, Correlation Analysis for `|r| >= 0.6`, Outlier Detection, Key Influencing Factors, Key Insights, and Conclusion and Recommendations) with embedded tables and charts.

## Tech Stack

- **Language**: Python 3
- **Data & Statistics**: `pandas`, `numpy`, `scikit-learn`
- **Visualization**: `matplotlib`, `seaborn`
- **Report Generation**: `python-docx`

## Prerequisites

- Python 3.10+
- `pip`

## Installation

1. Clone the repository:

   ```bash
   git clone https://github.com/punitha637/Exploratory-Data-Analysis-EDA-Project.git
   cd Exploratory-Data-Analysis-EDA-Project
   ```

2. (Recommended) Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   # Windows PowerShell
   .venv\Scripts\Activate.ps1
   # macOS / Linux
   source .venv/bin/activate
   ```

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

## Usage

### Run with the built-in Wine Recognition dataset

```bash
python eda_project.py
```

### Run with a custom CSV dataset

```bash
python eda_project.py path/to/your_data.csv target_column
```

Running the script creates or overwrites `charts/*.png`, `summary_statistics.csv`, `feature_influence.csv`, and `EDA_Report.docx` in the current working directory.

## Sample Output (Wine Recognition Dataset)

Top 4 influencing features ranked by mutual information in [feature_influence.csv](feature_influence.csv):

| Feature | Mutual Info | F-score |
| --- | ---: | ---: |
| `flavanoids` | 0.6676 | 233.9259 |
| `proline` | 0.5774 | 207.9204 |
| `color_intensity` | 0.5483 | 120.6640 |
| `od280/od315_of_diluted_wines` | 0.5162 | 189.9723 |

### Sample Visualizations

| Class Distribution | Feature Influence |
| :---: | :---: |
| ![Target Class Distribution](charts/01_class_distribution.png) | ![Feature Influence](charts/05_feature_influence.png) |

| Correlation Heatmap | Top Features Boxplots |
| :---: | :---: |
| ![Correlation Heatmap](charts/03_correlation_heatmap.png) | ![Top Features Boxplots](charts/06_top_features_boxplots.png) |

## Project Structure

```text
.
├── charts/
│   ├── 01_class_distribution.png
│   ├── 02_histograms.png
│   ├── 03_correlation_heatmap.png
│   ├── 04_outliers.png
│   ├── 05_feature_influence.png
│   ├── 06_top_features_boxplots.png
│   └── 07_pairplot_top_features.png
├── eda_project.py              # Main EDA pipeline and Word report generator
├── EDA_Report.docx             # Generated report for the Wine dataset
├── feature_influence.csv       # ANOVA F-score, p-value, and mutual information table
├── LICENSE                     # MIT License
├── README.md
├── requirements.txt            # Python package dependencies
└── summary_statistics.csv      # Descriptive statistics table
```

## Limitations

- Designed for **classification** targets (`f_classif` and `mutual_info_classif`) and numeric feature columns without missing values (`NaN` values are not imputed before scoring).
- Requires at least 4 numeric features (for the 2x2 top-feature boxplots) and at least one IQR outlier if generating `04_outliers.png`.
- One scale-example note in Section 3 of `EDA_Report.docx` references `proline` and `hue` from the default Wine dataset.
- Outputs are written directly to the current working directory, overwriting previous output files.

## Contributing

Issues and pull requests are welcome. Please open an issue before making substantial changes.

## License

This project is licensed under the [MIT License](LICENSE).
