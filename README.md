# IPL Cricket Analytics Dashboard 🏏

An interactive, modular, and visually rich Python dashboard to analyze Indian Premier League (IPL) cricket data. This project processes ball-by-ball IPL statistics to uncover career metrics for batsmen and bowlers, toss decision advantages, venue-specific win profiles, and match phase distributions.

---

## 🌟 Features

- **Global & Season Filters**: Clean metrics dynamically update based on the selected IPL season.
- **Overview & KPI Metrics**: Instantly see key indicators like total matches, runs, sixes, and the season's top performing team.
- **Batsman Career Analyzer**: Deep dive into individual batsmen's stats (Innings, Runs, SR, Average, Boundaries, and Milestones like 50s/100s) alongside season and match phase distributions.
- **Bowler Career Analyzer**: Deep dive into individual bowlers' stats (Wickets, Economy, Bowling Average, Best Bowling Figures, and 5W Hauls) split by match phases.
- **Team & Venue Stats**: Complete head-to-head win-loss matrix, venue win splits (Defending vs Chasing), and detailed toss decision analyses.

---

## 📂 Project Structure

```
ipl-dashboard/
├── data/                   # Raw CSV datasets
│   ├── matches.csv
│   └── deliveries.csv
├── notebooks/
│   └── eda.ipynb           # Step-by-step exploratory analysis
├── src/
│   ├── __init__.py         # Package initialization
│   ├── constants.py        # Centralized column names & constants
│   ├── data_loader.py      # Load and merge CSV datasets
│   ├── preprocessing.py    # Handling missing values & feature engineering
│   ├── analysis.py         # Computational statistics and analysis metrics
│   └── visualizations.py   # Reusable Plotly graphing functions
├── app.py                  # Streamlit dashboard application
├── requirements.txt        # Project dependencies
└── README.md               # Documentation
```

---

## ⚙️ Installation & Usage

### Prerequisite: Download the Dataset
1. Visit the [Kaggle IPL Dataset](https://www.kaggle.com/datasets/ramjidoolla/ipl-data-set).
2. Download the files `matches.csv` and `deliveries.csv`.
3. Create a folder named `data` in the project root directory and place the downloaded CSV files inside it.

### Setup and Running instructions

1. **Clone or Navigate to the Directory**:
   ```bash
   cd "ipl-dashboard"
   ```

2. **Create a Virtual Environment (Optional but recommended)**:
   ```bash
   python -m venv venv
   # On Windows:
   venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the Streamlit Dashboard**:
   ```bash
   streamlit run app.py
   ```
   *The dashboard will automatically open in your default browser at `http://localhost:8501`.*

5. **Run the Exploratory Notebook**:
   ```bash
   jupyter notebook notebooks/eda.ipynb
   ```

---

## 📊 Key Insights Extracted

1. **Toss Winner Advantage**: Winning the toss provides a slight psychological benefit but is not a guarantee of winning the match (~50-52% win rate for toss winners). Chasing (fielding first) is heavily preferred in recent seasons.
2. **First vs Second Batting**: The winning distribution is closely balanced, but certain venues present a massive bias towards defending or chasing due to dew factors, pitch deterioration, and boundary sizes.
3. **Phase-wise Performance**: 
   - **Powerplay (Overs 1-6)**: High scoring rates with low risk, as fielding restrictions apply.
   - **Middle Overs (Overs 7-15)**: Focus shifts to spin, lower boundaries per over, and stable run accumulation.
   - **Death Overs (Overs 16-20)**: Extreme high-risk, high-reward phase. Run rates spike upwards of 9.5 runs/over, accompanied by a higher frequency of wickets.
4. **All-time Leaders**: Elite batsmen like Virat Kohli and Suresh Raina dominate the runs leaderboard, while bowlers like Lasith Malinga hold all-time wicket records with low economy rates in the death overs.

---

## 📸 Screenshots (Placeholders)

*Run the Streamlit application to experience the interactive charts.*

| Overview & KPI Dashboard | Batsman Analyzer |
|:---:|:---:|
| ![Overview Placeholder](https://raw.githubusercontent.com/streamlit/app-sharing-templates/master/assets/streamlit-logo.png) | ![Batsman Analyzer Placeholder](https://raw.githubusercontent.com/streamlit/app-sharing-templates/master/assets/streamlit-logo.png) |
