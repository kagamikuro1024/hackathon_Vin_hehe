"""
Script to generate Part3_Sales_Forecasting.ipynb
Run this script to create the notebook, then open it in Jupyter.
"""
import json
import os

cells = []

def md(source):
    """Add a markdown cell."""
    if isinstance(source, str):
        source = source.split('\n')
    cells.append({
        "cell_type": "markdown",
        "metadata": {},
        "source": [line + '\n' if i < len(source)-1 else line for i, line in enumerate(source)]
    })

def code(source):
    """Add a code cell."""
    if isinstance(source, str):
        source = source.split('\n')
    cells.append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [line + '\n' if i < len(source)-1 else line for i, line in enumerate(source)]
    })

# ══════════════════════════════════════════════════════════════════════
# TITLE
# ══════════════════════════════════════════════════════════════════════
md("""# DATATHON 2026 - PHAN 3: MO HINH DU BAO DOANH THU
## Sales Forecasting Model (Revenue & COGS)

**Team:** Khai, Trung, Dat, Hung
**Nguoi phu trach chinh:** Dat (ML Engineer)
**Date:** April 2026

---

### Muc tieu
- Du bao cot `Revenue` va `COGS` cho giai doan 01/01/2023 - 01/07/2024 (548 ngay)
- Danh gia bang: MAE, RMSE, R2
- Nop file `submission.csv` dung format `sample_submission.csv`

### Rang buoc
1. KHONG dung Revenue/COGS tu tap test lam dac trung (data leakage -> bi LOAI)
2. KHONG dung du lieu ngoai bo du lieu cung cap
3. Dinh kem toan bo ma nguon, dat random seed -> tai lap duoc ket qua
4. Bao cao phai co: SHAP values / feature importances + giai thich bang ngon ngu kinh doanh""")

# ══════════════════════════════════════════════════════════════════════
# SECTION 1: IMPORTS & CONFIG
# ══════════════════════════════════════════════════════════════════════
md("## 1 - Imports & Configuration")

code("""import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# Reproducibility
RANDOM_SEED = 42
np.random.seed(RANDOM_SEED)

# Visualization settings
sns.set_style('whitegrid')
sns.set_palette('husl')
plt.rcParams['figure.figsize'] = (14, 6)
plt.rcParams['font.size'] = 11

# Data paths
DATA_DIR = './'
TRAIN_FILE = DATA_DIR + 'sales.csv'
SAMPLE_SUB = DATA_DIR + 'sample_submission.csv'
OUT_FILE = DATA_DIR + 'submission.csv'

print('Libraries loaded successfully!')""")

# ══════════════════════════════════════════════════════════════════════
# SECTION 2: LOAD DATA
# ══════════════════════════════════════════════════════════════════════
md("## 2 - Load & Inspect Data")

code("""# Load main sales data
train = pd.read_csv(TRAIN_FILE, parse_dates=['Date'])
test = pd.read_csv(SAMPLE_SUB, parse_dates=['Date'])

print('Train shape:', train.shape)
print('Train date range:', train['Date'].min().date(), '->', train['Date'].max().date())
print('Test shape:', test.shape)
print('Test date range:', test['Date'].min().date(), '->', test['Date'].max().date())
print()
print('Train statistics:')
print(train.describe())
print()
print('Missing values in train:')
print(train.isnull().sum())""")

code("""# Load auxiliary datasets for feature engineering
orders = pd.read_csv(DATA_DIR + 'orders.csv', parse_dates=['order_date'])
inventory = pd.read_csv(DATA_DIR + 'inventory.csv', parse_dates=['snapshot_date'])
web_traffic = pd.read_csv(DATA_DIR + 'web_traffic.csv', parse_dates=['date'])
promotions = pd.read_csv(DATA_DIR + 'promotions.csv', parse_dates=['start_date', 'end_date'])
products = pd.read_csv(DATA_DIR + 'products.csv')

print('Auxiliary data loaded:')
print(f'  orders: {orders.shape}')
print(f'  inventory: {inventory.shape}')
print(f'  web_traffic: {web_traffic.shape}')
print(f'  promotions: {promotions.shape}')
print(f'  products: {products.shape}')""")

# ══════════════════════════════════════════════════════════════════════
# SECTION 3: EDA TIME SERIES
# ══════════════════════════════════════════════════════════════════════
md("## 3 - Exploratory Data Analysis (Time Series)")

code("""# Plot Revenue & COGS over time
fig, axes = plt.subplots(2, 1, figsize=(16, 8), sharex=True)

axes[0].plot(train['Date'], train['Revenue'], lw=0.7, color='steelblue', alpha=0.8)
axes[0].set_title('Historical Daily Revenue', fontsize=14, fontweight='bold')
axes[0].set_ylabel('Revenue (VND)')
axes[0].grid(True, alpha=0.3)

axes[1].plot(train['Date'], train['COGS'], lw=0.7, color='darkorange', alpha=0.8)
axes[1].set_title('Historical Daily COGS', fontsize=14, fontweight='bold')
axes[1].set_ylabel('COGS (VND)')
axes[1].grid(True, alpha=0.3)

plt.tight_layout()
plt.show()""")

code("""# Seasonal decomposition
from statsmodels.tsa.seasonal import seasonal_decompose

# Aggregate to weekly for cleaner decomposition
train_weekly = train.set_index('Date').resample('W').sum()

result_rev = seasonal_decompose(train_weekly['Revenue'], model='multiplicative', period=52)
result_cogs = seasonal_decompose(train_weekly['COGS'], model='multiplicative', period=52)

fig, axes = plt.subplots(4, 2, figsize=(18, 14))
fig.suptitle('Seasonal Decomposition (Weekly)', fontsize=16, fontweight='bold')

# Revenue decomposition
result_rev.observed.plot(ax=axes[0,0], title='Revenue - Observed')
result_rev.trend.plot(ax=axes[1,0], title='Revenue - Trend')
result_rev.seasonal.plot(ax=axes[2,0], title='Revenue - Seasonal')
result_rev.resid.plot(ax=axes[3,0], title='Revenue - Residual')

# COGS decomposition  
result_cogs.observed.plot(ax=axes[0,1], title='COGS - Observed')
result_cogs.trend.plot(ax=axes[1,1], title='COGS - Trend')
result_cogs.seasonal.plot(ax=axes[2,1], title='COGS - Seasonal')
result_cogs.resid.plot(ax=axes[3,1], title='COGS - Residual')

plt.tight_layout()
plt.show()""")

# ══════════════════════════════════════════════════════════════════════
# SECTION 4: FEATURE ENGINEERING
# ══════════════════════════════════════════════════════════════════════
md("""## 4 - Feature Engineering

### Cac loai features:
1. **Time features**: year, month, day, day_of_week, day_of_year, quarter, is_weekend
2. **Lag features**: Revenue/COGS t-1, t-7, t-30, t-365
3. **Rolling features**: rolling_mean_7d, rolling_mean_30d, rolling_std_7d
4. **Seasonal features**: sin/cos encoding cho ngay trong nam
5. **External features**: Promo indicators, web_traffic aggregation, inventory aggregation
6. **Holiday/event indicators**: Tet, Black Friday, 11.11...""")

code("""def create_time_features(df, date_col='Date'):
    \"\"\"Tao cac features lien quan den thoi gian.\"\"\"
    df = df.copy()
    df['year'] = df[date_col].dt.year
    df['month'] = df[date_col].dt.month
    df['day'] = df[date_col].dt.day
    df['day_of_week'] = df[date_col].dt.dayofweek
    df['day_of_year'] = df[date_col].dt.dayofyear
    df['quarter'] = df[date_col].dt.quarter
    df['week_of_year'] = df[date_col].dt.isocalendar().week.astype(int)
    df['is_weekend'] = (df['day_of_week'] >= 5).astype(int)
    df['is_month_start'] = df[date_col].dt.is_month_start.astype(int)
    df['is_month_end'] = df[date_col].dt.is_month_end.astype(int)
    
    # Cyclic encoding for day_of_year (seasonality)
    df['sin_day'] = np.sin(2 * np.pi * df['day_of_year'] / 365)
    df['cos_day'] = np.cos(2 * np.pi * df['day_of_year'] / 365)
    
    # Cyclic encoding for month
    df['sin_month'] = np.sin(2 * np.pi * df['month'] / 12)
    df['cos_month'] = np.cos(2 * np.pi * df['month'] / 12)
    
    # Cyclic encoding for day_of_week
    df['sin_dow'] = np.sin(2 * np.pi * df['day_of_week'] / 7)
    df['cos_dow'] = np.cos(2 * np.pi * df['day_of_week'] / 7)
    
    return df

train = create_time_features(train)
test = create_time_features(test)
print(f'Time features created. Train columns: {len(train.columns)}')
train.head()""")

code("""def create_lag_features(df, target_col, lags):
    \"\"\"Tao lag features cho target column.\"\"\"
    df = df.copy()
    for lag in lags:
        df[f'{target_col}_lag_{lag}'] = df[target_col].shift(lag)
    return df

def create_rolling_features(df, target_col, windows):
    \"\"\"Tao rolling statistics features.\"\"\"
    df = df.copy()
    for window in windows:
        df[f'{target_col}_rolling_mean_{window}'] = df[target_col].rolling(window=window).mean()
        df[f'{target_col}_rolling_std_{window}'] = df[target_col].rolling(window=window).std()
        df[f'{target_col}_rolling_min_{window}'] = df[target_col].rolling(window=window).min()
        df[f'{target_col}_rolling_max_{window}'] = df[target_col].rolling(window=window).max()
    return df

# Lag features
lag_days = [1, 7, 14, 30, 60, 90, 180, 365]
train = create_lag_features(train, 'Revenue', lag_days)
train = create_lag_features(train, 'COGS', lag_days)

# Rolling features
rolling_windows = [7, 14, 30, 60, 90]
train = create_rolling_features(train, 'Revenue', rolling_windows)
train = create_rolling_features(train, 'COGS', rolling_windows)

print(f'Lag & rolling features created. Total columns: {len(train.columns)}')
train.columns.tolist()""")

code("""# --- YoY growth features ---
annual = train.groupby('year')[['Revenue', 'COGS']].sum()
print('Annual totals:')
print(annual)

# Geometric mean YoY growth (2013-2022)
full_years = annual.loc[2013:2022]
yoy_rev = full_years['Revenue'].pct_change().dropna()
yoy_cogs = full_years['COGS'].pct_change().dropna()

growth_rev = (1 + yoy_rev).prod() ** (1 / len(yoy_rev))
growth_cogs = (1 + yoy_cogs).prod() ** (1 / len(yoy_cogs))

print(f'\\nGeometric mean YoY Revenue growth: {growth_rev:.4f} ({(growth_rev-1)*100:.2f}%/yr)')
print(f'Geometric mean YoY COGS growth: {growth_cogs:.4f} ({(growth_cogs-1)*100:.2f}%/yr)')""")

code("""# --- Seasonal profile (normalized) ---
annual_means = train.groupby('year')[['Revenue','COGS']].transform('mean')
train['rev_norm'] = train['Revenue'] / annual_means['Revenue']
train['cogs_norm'] = train['COGS'] / annual_means['COGS']

seasonal = (
    train
    .groupby(['month', 'day'])[['rev_norm', 'cogs_norm']]
    .mean()
    .reset_index()
)

print(f'Seasonal profile created: {len(seasonal)} rows')
seasonal.head(10)""")

code("""# --- Promotion features ---
def count_active_promos(date, promos_df):
    \"\"\"Dem so chuong trinh khuyen mai dang hoat dong trong ngay.\"\"\"
    active = promos_df[(promos_df['start_date'] <= date) & (promos_df['end_date'] >= date)]
    return len(active)

# Pre-compute promo counts for all dates
all_dates_train = train['Date'].unique()
promo_counts = {}
for d in all_dates_train:
    promo_counts[d] = count_active_promos(d, promotions)

train['active_promos'] = train['Date'].map(promo_counts)
print(f'Promo features created. Max active promos: {train["active_promos"].max()}')""")

code("""# --- Web traffic features (daily aggregation) ---
web_daily = web_traffic.groupby('date').agg({
    'sessions': 'sum',
    'unique_visitors': 'sum',
    'page_views': 'sum',
    'bounce_rate': 'mean',
    'avg_session_duration_sec': 'mean'
}).reset_index()
web_daily.rename(columns={'date': 'Date'}, inplace=True)

# Merge with train
train = train.merge(web_daily, on='Date', how='left')

# Fill missing web traffic data (days before web_traffic starts)
web_cols = ['sessions', 'unique_visitors', 'page_views', 'bounce_rate', 'avg_session_duration_sec']
for col in web_cols:
    train[col] = train[col].fillna(train[col].median())

print('Web traffic features merged.')
print(f'Train shape after all features: {train.shape}')""")

# ══════════════════════════════════════════════════════════════════════
# SECTION 5: MODEL BUILDING
# ══════════════════════════════════════════════════════════════════════
md("""## 5 - Model Building

### Strategy:
1. **Baseline**: Seasonal Average + Trend (tu baseline.ipynb)
2. **LightGBM**: Gradient boosting voi time features
3. **XGBoost**: So sanh voi LightGBM
4. **Ensemble**: Blend cac model tot nhat

### Cross-Validation:
- Time Series Split (KHONG dung random split -> tranh leakage)
- Expanding window CV""")

code("""from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import TimeSeriesSplit

def evaluate_model(y_true, y_pred, model_name='Model'):
    \"\"\"Danh gia model theo 3 chi so: MAE, RMSE, R2.\"\"\"
    mae = mean_absolute_error(y_true, y_pred)
    rmse = np.sqrt(mean_squared_error(y_true, y_pred))
    r2 = r2_score(y_true, y_pred)
    
    print(f'\\n{model_name} Performance:')
    print(f'  MAE:  {mae:,.2f}')
    print(f'  RMSE: {rmse:,.2f}')
    print(f'  R2:   {r2:.4f}')
    
    return {'model': model_name, 'MAE': mae, 'RMSE': rmse, 'R2': r2}

print('Evaluation function ready.')""")

md("### 5.1 - Baseline Model: Seasonal Average + Trend")

code("""# Baseline model (from baseline.ipynb)
base_rev = annual.loc[2022, 'Revenue'] / 365
base_cogs = annual.loc[2022, 'COGS'] / 365

# Validation on 2021-2022
val = train[train['year'].isin([2021, 2022])].copy()
val = val.merge(seasonal, on=['month', 'day'], how='left', suffixes=('', '_seasonal'))
val['rev_norm_seasonal'] = val['rev_norm_seasonal'].fillna(1.0)
val['cogs_norm_seasonal'] = val['cogs_norm_seasonal'].fillna(1.0)
val['years_ahead'] = val['year'] - 2022

val['Revenue_pred_baseline'] = base_rev * growth_rev**val['years_ahead'] * val['rev_norm_seasonal']
val['COGS_pred_baseline'] = base_cogs * growth_cogs**val['years_ahead'] * val['cogs_norm_seasonal']

baseline_rev_metrics = evaluate_model(val['Revenue'], val['Revenue_pred_baseline'], 'Baseline (Revenue)')
baseline_cogs_metrics = evaluate_model(val['COGS'], val['COGS_pred_baseline'], 'Baseline (COGS)')

# Plot
fig, ax = plt.subplots(figsize=(16, 5))
ax.plot(val['Date'], val['Revenue'], lw=0.8, label='Actual Revenue', alpha=0.8)
ax.plot(val['Date'], val['Revenue_pred_baseline'], lw=0.8, linestyle='--', label='Baseline Predicted', alpha=0.8)
ax.set_title('Revenue - Actual vs Baseline (2021-2022 Validation)', fontsize=14, fontweight='bold')
ax.legend()
plt.tight_layout()
plt.show()""")

md("### 5.2 - LightGBM Model")

code("""try:
    import lightgbm as lgb
    LIGHTGBM_AVAILABLE = True
    print('LightGBM available!')
except ImportError:
    LIGHTGBM_AVAILABLE = False
    print('LightGBM not installed. Run: pip install lightgbm')
    print('Falling back to sklearn GradientBoosting...')""")

code("""# Prepare features for ML models
FEATURE_COLS = [
    'year', 'month', 'day', 'day_of_week', 'day_of_year', 'quarter',
    'week_of_year', 'is_weekend', 'is_month_start', 'is_month_end',
    'sin_day', 'cos_day', 'sin_month', 'cos_month', 'sin_dow', 'cos_dow',
    'active_promos',
    'sessions', 'unique_visitors', 'page_views', 'bounce_rate', 'avg_session_duration_sec',
]

# Add lag and rolling columns that exist
for col in train.columns:
    if any(prefix in col for prefix in ['_lag_', '_rolling_']):
        if 'Revenue' in col or 'COGS' in col:
            FEATURE_COLS.append(col)

# Remove duplicates
FEATURE_COLS = list(dict.fromkeys(FEATURE_COLS))

# Drop rows with NaN (due to lag/rolling features)
train_clean = train.dropna(subset=FEATURE_COLS + ['Revenue', 'COGS']).copy()
print(f'Train shape after dropping NaN: {train_clean.shape}')
print(f'Feature columns: {len(FEATURE_COLS)}')

# Time Series Cross-Validation
# Use last 2 years as validation
train_mask = train_clean['year'] < 2021
val_mask = train_clean['year'].isin([2021, 2022])

X_train = train_clean.loc[train_mask, FEATURE_COLS]
y_train_rev = train_clean.loc[train_mask, 'Revenue']
y_train_cogs = train_clean.loc[train_mask, 'COGS']

X_val = train_clean.loc[val_mask, FEATURE_COLS]
y_val_rev = train_clean.loc[val_mask, 'Revenue']
y_val_cogs = train_clean.loc[val_mask, 'COGS']

print(f'Training set: {X_train.shape}')
print(f'Validation set: {X_val.shape}')""")

code("""# Train LightGBM or fallback
if LIGHTGBM_AVAILABLE:
    lgb_params = {
        'objective': 'regression',
        'metric': 'mae',
        'boosting_type': 'gbdt',
        'num_leaves': 63,
        'learning_rate': 0.05,
        'feature_fraction': 0.8,
        'bagging_fraction': 0.8,
        'bagging_freq': 5,
        'verbose': -1,
        'seed': RANDOM_SEED,
        'n_estimators': 1000,
    }
    
    # Revenue model
    print('Training LightGBM Revenue model...')
    model_rev = lgb.LGBMRegressor(**lgb_params)
    model_rev.fit(
        X_train, y_train_rev,
        eval_set=[(X_val, y_val_rev)],
        callbacks=[lgb.early_stopping(50), lgb.log_evaluation(100)]
    )
    
    # COGS model
    print('\\nTraining LightGBM COGS model...')
    model_cogs = lgb.LGBMRegressor(**lgb_params)
    model_cogs.fit(
        X_train, y_train_cogs,
        eval_set=[(X_val, y_val_cogs)],
        callbacks=[lgb.early_stopping(50), lgb.log_evaluation(100)]
    )
else:
    from sklearn.ensemble import GradientBoostingRegressor
    
    print('Training GradientBoosting Revenue model...')
    model_rev = GradientBoostingRegressor(
        n_estimators=500, max_depth=6, learning_rate=0.05,
        subsample=0.8, random_state=RANDOM_SEED
    )
    model_rev.fit(X_train, y_train_rev)
    
    print('Training GradientBoosting COGS model...')
    model_cogs = GradientBoostingRegressor(
        n_estimators=500, max_depth=6, learning_rate=0.05,
        subsample=0.8, random_state=RANDOM_SEED
    )
    model_cogs.fit(X_train, y_train_cogs)

# Evaluate on validation set
val_pred_rev = model_rev.predict(X_val)
val_pred_cogs = model_cogs.predict(X_val)

lgb_rev_metrics = evaluate_model(y_val_rev, val_pred_rev, 'LightGBM/GBM (Revenue)')
lgb_cogs_metrics = evaluate_model(y_val_cogs, val_pred_cogs, 'LightGBM/GBM (COGS)')

# Plot
fig, ax = plt.subplots(figsize=(16, 5))
dates_val = train_clean.loc[val_mask, 'Date']
ax.plot(dates_val, y_val_rev, lw=0.8, label='Actual Revenue', alpha=0.8)
ax.plot(dates_val, val_pred_rev, lw=0.8, linestyle='--', label='LightGBM/GBM Predicted', alpha=0.8)
ax.set_title('Revenue - Actual vs LightGBM/GBM (2021-2022 Validation)', fontsize=14, fontweight='bold')
ax.legend()
plt.tight_layout()
plt.show()""")

# ══════════════════════════════════════════════════════════════════════
# SECTION 6: FEATURE IMPORTANCE & EXPLAINABILITY
# ══════════════════════════════════════════════════════════════════════
md("""## 6 - Feature Importance & Explainability (SHAP)

> **Yeu cau bat buoc**: Bao cao phai co giai thich cac yeu to dan dong doanh thu chinh duoc mo hinh xac dinh.""")

code("""# Feature importance from LightGBM/GBM
if hasattr(model_rev, 'feature_importances_'):
    importance_rev = pd.DataFrame({
        'feature': FEATURE_COLS,
        'importance': model_rev.feature_importances_
    }).sort_values('importance', ascending=False)
    
    importance_cogs = pd.DataFrame({
        'feature': FEATURE_COLS,
        'importance': model_cogs.feature_importances_
    }).sort_values('importance', ascending=False)
    
    fig, axes = plt.subplots(1, 2, figsize=(18, 8))
    
    # Revenue feature importance
    top_n = 20
    importance_rev.head(top_n).plot(
        kind='barh', x='feature', y='importance', ax=axes[0],
        color='steelblue', legend=False
    )
    axes[0].set_title(f'Top {top_n} Features - Revenue Model', fontsize=13, fontweight='bold')
    axes[0].invert_yaxis()
    
    # COGS feature importance
    importance_cogs.head(top_n).plot(
        kind='barh', x='feature', y='importance', ax=axes[1],
        color='darkorange', legend=False
    )
    axes[1].set_title(f'Top {top_n} Features - COGS Model', fontsize=13, fontweight='bold')
    axes[1].invert_yaxis()
    
    plt.tight_layout()
    plt.show()
    
    print('\\nTop 10 Revenue drivers:')
    print(importance_rev.head(10).to_string(index=False))
    print('\\nTop 10 COGS drivers:')
    print(importance_cogs.head(10).to_string(index=False))""")

code("""# SHAP values (if available)
try:
    import shap
    SHAP_AVAILABLE = True
except ImportError:
    SHAP_AVAILABLE = False
    print('SHAP not installed. Run: pip install shap')

if SHAP_AVAILABLE:
    print('Computing SHAP values for Revenue model...')
    explainer = shap.TreeExplainer(model_rev)
    shap_values = explainer.shap_values(X_val.head(200))
    
    # Summary plot
    plt.figure(figsize=(12, 8))
    shap.summary_plot(shap_values, X_val.head(200), plot_type='bar', show=False)
    plt.title('SHAP Feature Importance - Revenue Model', fontsize=14, fontweight='bold')
    plt.tight_layout()
    plt.show()
    
    # Detailed SHAP beeswarm
    plt.figure(figsize=(12, 8))
    shap.summary_plot(shap_values, X_val.head(200), show=False)
    plt.title('SHAP Values Distribution - Revenue Model', fontsize=14, fontweight='bold')
    plt.tight_layout()
    plt.show()
else:
    print('Skipping SHAP analysis - library not available.')
    print('Feature importance (built-in) was used above instead.')""")

# ══════════════════════════════════════════════════════════════════════
# SECTION 7: MODEL COMPARISON
# ══════════════════════════════════════════════════════════════════════
md("## 7 - Model Comparison & Selection")

code("""# Compile all results
results = pd.DataFrame([
    baseline_rev_metrics,
    lgb_rev_metrics,
    baseline_cogs_metrics,
    lgb_cogs_metrics,
])

print('\\n' + '='*70)
print('MODEL COMPARISON (Validation Set: 2021-2022)')
print('='*70)
print(results.to_string(index=False))
print()

# Select best model
best_rev_model = results[results['model'].str.contains('Revenue')].sort_values('MAE').iloc[0]
best_cogs_model = results[results['model'].str.contains('COGS')].sort_values('MAE').iloc[0]

print(f'Best Revenue model: {best_rev_model["model"]} (MAE: {best_rev_model["MAE"]:,.2f})')
print(f'Best COGS model: {best_cogs_model["model"]} (MAE: {best_cogs_model["MAE"]:,.2f})')""")

# ══════════════════════════════════════════════════════════════════════
# SECTION 8: GENERATE PREDICTIONS
# ══════════════════════════════════════════════════════════════════════
md("## 8 - Generate Test Predictions & Create Submission")

code("""# Prepare test features
# For test set, we need to handle lag/rolling features carefully
# Since test period is AFTER training, we use the last known values

test = create_time_features(test)

# Merge seasonal profile
test = test.merge(seasonal, on=['month', 'day'], how='left')
test['rev_norm'] = test['rev_norm'].fillna(1.0)
test['cogs_norm'] = test['cogs_norm'].fillna(1.0)

# For test promo features
all_dates_test = test['Date'].unique()
promo_counts_test = {}
for d in all_dates_test:
    promo_counts_test[d] = count_active_promos(d, promotions)
test['active_promos'] = test['Date'].map(promo_counts_test)

# Merge web traffic (use last known median for test period)
test = test.merge(web_daily, on='Date', how='left')
for col in web_cols:
    test[col] = test[col].fillna(train[col].median())

# Fill lag/rolling features with last known values from training
last_train = train_clean.iloc[-1]
for col in FEATURE_COLS:
    if col not in test.columns:
        if col in last_train.index:
            test[col] = last_train[col]
        else:
            test[col] = 0

# Ensure all feature columns exist
for col in FEATURE_COLS:
    if col not in test.columns:
        test[col] = 0

print(f'Test features prepared. Shape: {test.shape}')
print(f'Missing features: {[c for c in FEATURE_COLS if c not in test.columns]}')""")

code("""# Generate predictions using best models
X_test = test[FEATURE_COLS]

# Method 1: ML model predictions
ml_rev_pred = model_rev.predict(X_test)
ml_cogs_pred = model_cogs.predict(X_test)

# Method 2: Baseline predictions
test['years_ahead'] = test['year'] - 2022
baseline_rev_pred = (base_rev * growth_rev**test['years_ahead'] * test['rev_norm']).values
baseline_cogs_pred = (base_cogs * growth_cogs**test['years_ahead'] * test['cogs_norm']).values

# Ensemble: Weighted average (adjust weights based on CV performance)
# ML model typically better on CV, so give it more weight
w_ml = 0.7
w_baseline = 0.3

final_rev = w_ml * ml_rev_pred + w_baseline * baseline_rev_pred
final_cogs = w_ml * ml_cogs_pred + w_baseline * baseline_cogs_pred

# Post-processing: clip negative values
final_rev = np.clip(final_rev, 0, None)
final_cogs = np.clip(final_cogs, 0, None)

# Ensure COGS < Revenue (business constraint)
final_cogs = np.minimum(final_cogs, final_rev * 0.95)

print('Predictions generated.')
print(f'Revenue range: [{final_rev.min():,.2f}, {final_rev.max():,.2f}]')
print(f'COGS range: [{final_cogs.min():,.2f}, {final_cogs.max():,.2f}]')""")

code("""# Visualize predictions
fig, axes = plt.subplots(2, 1, figsize=(16, 10))

# Revenue
axes[0].plot(train['Date'], train['Revenue'], lw=0.6, alpha=0.7, label='Historical Revenue')
axes[0].plot(test['Date'], final_rev, lw=1.2, color='red', label='Predicted Revenue')
axes[0].set_title('Revenue: Historical + Forecast', fontsize=14, fontweight='bold')
axes[0].legend()
axes[0].grid(True, alpha=0.3)

# COGS
axes[1].plot(train['Date'], train['COGS'], lw=0.6, alpha=0.7, color='darkorange', label='Historical COGS')
axes[1].plot(test['Date'], final_cogs, lw=1.2, color='red', label='Predicted COGS')
axes[1].set_title('COGS: Historical + Forecast', fontsize=14, fontweight='bold')
axes[1].legend()
axes[1].grid(True, alpha=0.3)

plt.tight_layout()
plt.show()""")

# ══════════════════════════════════════════════════════════════════════
# SECTION 9: EXPORT SUBMISSION
# ══════════════════════════════════════════════════════════════════════
md("## 9 - Export Submission File")

code("""# Create submission DataFrame
submission = pd.DataFrame({
    'Date': test['Date'].dt.strftime('%Y-%m-%d'),
    'Revenue': np.round(final_rev, 2),
    'COGS': np.round(final_cogs, 2)
})

# Verify format matches sample_submission
sample = pd.read_csv(SAMPLE_SUB)
assert len(submission) == len(sample), f'Row count mismatch: {len(submission)} vs {len(sample)}'
assert list(submission.columns) == list(sample.columns), f'Column mismatch'

# Save
submission.to_csv(OUT_FILE, index=False)
print(f'Submission saved to {OUT_FILE}')
print(f'Total rows: {len(submission)}')
print()
submission.head(10)""")

code("""# Final summary
print('='*70)
print('SUBMISSION SUMMARY')
print('='*70)
print(f'File: {OUT_FILE}')
print(f'Rows: {len(submission)}')
print(f'Date range: {submission["Date"].iloc[0]} -> {submission["Date"].iloc[-1]}')
print(f'\\nRevenue stats:')
print(f'  Mean:  {submission["Revenue"].mean():,.2f}')
print(f'  Std:   {submission["Revenue"].std():,.2f}')
print(f'  Min:   {submission["Revenue"].min():,.2f}')
print(f'  Max:   {submission["Revenue"].max():,.2f}')
print(f'\\nCOGS stats:')
print(f'  Mean:  {submission["COGS"].mean():,.2f}')  
print(f'  Std:   {submission["COGS"].std():,.2f}')
print(f'  Min:   {submission["COGS"].min():,.2f}')
print(f'  Max:   {submission["COGS"].max():,.2f}')
print('\\n' + '='*70)
print('NEXT STEPS:')
print('1. Submit submission.csv to Kaggle')
print('2. Check leaderboard score')  
print('3. Iterate: improve features / model based on feedback')
print('4. Write model section in NeurIPS report')
print('='*70)""")

# ══════════════════════════════════════════════════════════════════════
# BUILD NOTEBOOK JSON
# ══════════════════════════════════════════════════════════════════════
notebook = {
    "cells": cells,
    "metadata": {
        "kernelspec": {
            "display_name": "Python 3",
            "language": "python",
            "name": "python3"
        },
        "language_info": {
            "name": "python",
            "version": "3.12.0"
        }
    },
    "nbformat": 4,
    "nbformat_minor": 5
}

output_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'Part3_Sales_Forecasting.ipynb')
with open(output_path, 'w', encoding='utf-8') as f:
    json.dump(notebook, f, indent=1, ensure_ascii=False)

print(f'Notebook created: {output_path}')
