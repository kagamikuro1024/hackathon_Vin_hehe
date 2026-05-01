# Clean, enhanced version - no unicode issues

# ===== Cell 1 =====
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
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
DATA_DIR = '../datathon-2026-round-1/'
TRAIN_FILE = DATA_DIR + 'sales.csv'
SAMPLE_SUB = DATA_DIR + 'sample_submission.csv'
OUT_FILE = './submission.csv'

print('[INFO] Libraries loaded successfully')

# ===== Cell 2 =====
# Load main sales data
train = pd.read_csv(TRAIN_FILE, parse_dates=['Date'])
test = pd.read_csv(SAMPLE_SUB, parse_dates=['Date'])

print('[DATA] Train shape:', train.shape)
print('[DATA] Train date range:', train['Date'].min().date(), 'to', train['Date'].max().date())
print('[DATA] Test shape:', test.shape)
print('[DATA] Test date range:', test['Date'].min().date(), 'to', test['Date'].max().date())
print()

# Load auxiliary datasets
orders = pd.read_csv(DATA_DIR + 'orders.csv', parse_dates=['order_date'])
inventory = pd.read_csv(DATA_DIR + 'inventory.csv', parse_dates=['snapshot_date'])
web_traffic = pd.read_csv(DATA_DIR + 'web_traffic.csv', parse_dates=['date'])
promotions = pd.read_csv(DATA_DIR + 'promotions.csv', parse_dates=['start_date', 'end_date'])
products = pd.read_csv(DATA_DIR + 'products.csv')

print('[DATA] Auxiliary data loaded:')
print('  orders:', orders.shape)
print('  inventory:', inventory.shape)
print('  web_traffic:', web_traffic.shape)
print('  promotions:', promotions.shape)
print('  products:', products.shape)

# Load additional auxiliary datasets with try/except
order_items = None
customers = None
returns = None
reviews = None
payments = None
shipments = None
geography = None

try:
    order_items = pd.read_csv(DATA_DIR + 'order_items.csv')
    print('  order_items:', order_items.shape)
except Exception as e:
    print(f'  order_items: NOT LOADED ({type(e).__name__})')

try:
    # Detect date column automatically
    cust_df = pd.read_csv(DATA_DIR + 'customers.csv')
    date_col = 'registration_date' if 'registration_date' in cust_df.columns else 'signup_date'
    if date_col in cust_df.columns:
        customers = pd.read_csv(DATA_DIR + 'customers.csv', parse_dates=[date_col])
        print('  customers:', customers.shape)
    else:
        customers = cust_df
        print('  customers (no date column):', customers.shape)
except Exception as e:
    print(f'  customers: NOT LOADED ({type(e).__name__})')

try:
    # Detect date column automatically
    ret_df = pd.read_csv(DATA_DIR + 'returns.csv')
    date_col = 'return_date' if 'return_date' in ret_df.columns else ret_df.columns[0]
    if pd.api.types.is_datetime64_any_dtype(ret_df[date_col]) or 'date' in date_col.lower():
        returns = pd.read_csv(DATA_DIR + 'returns.csv', parse_dates=[date_col])
    else:
        returns = ret_df
    print('  returns:', returns.shape)
except Exception as e:
    print(f'  returns: NOT LOADED ({type(e).__name__})')

try:
    # Detect date column automatically
    rev_df = pd.read_csv(DATA_DIR + 'reviews.csv')
    date_col = 'review_date' if 'review_date' in rev_df.columns else rev_df.columns[0]
    if pd.api.types.is_datetime64_any_dtype(rev_df[date_col]) or 'date' in date_col.lower():
        reviews = pd.read_csv(DATA_DIR + 'reviews.csv', parse_dates=[date_col])
    else:
        reviews = rev_df
    print('  reviews:', reviews.shape)
except Exception as e:
    print(f'  reviews: NOT LOADED ({type(e).__name__})')

try:
    # Detect date column automatically
    pay_df = pd.read_csv(DATA_DIR + 'payments.csv')
    date_col = 'payment_date' if 'payment_date' in pay_df.columns else pay_df.columns[0]
    if pd.api.types.is_datetime64_any_dtype(pay_df[date_col]) or 'date' in date_col.lower():
        payments = pd.read_csv(DATA_DIR + 'payments.csv', parse_dates=[date_col])
    else:
        payments = pay_df
    print('  payments:', payments.shape)
except Exception as e:
    print(f'  payments: NOT LOADED ({type(e).__name__})')

try:
    # Detect date columns automatically
    ship_df = pd.read_csv(DATA_DIR + 'shipments.csv')
    date_cols = [c for c in ['ship_date', 'delivery_date'] if c in ship_df.columns]
    if date_cols:
        shipments = pd.read_csv(DATA_DIR + 'shipments.csv', parse_dates=date_cols)
    else:
        shipments = ship_df
    print('  shipments:', shipments.shape)
except Exception as e:
    print(f'  shipments: NOT LOADED ({type(e).__name__})')

try:
    geography = pd.read_csv(DATA_DIR + 'geography.csv')
    print('  geography:', geography.shape)
except Exception as e:
    print(f'  geography: NOT LOADED ({type(e).__name__})')

# ===== Cell 3 =====
def create_time_features(df, date_col='Date'):
    """Create time-based features."""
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

    # Cyclic encoding for seasonality
    df['sin_day'] = np.sin(2 * np.pi * df['day_of_year'] / 365)
    df['cos_day'] = np.cos(2 * np.pi * df['day_of_year'] / 365)
    df['sin_month'] = np.sin(2 * np.pi * df['month'] / 12)
    df['cos_month'] = np.cos(2 * np.pi * df['month'] / 12)
    df['sin_dow'] = np.sin(2 * np.pi * df['day_of_week'] / 7)
    df['cos_dow'] = np.cos(2 * np.pi * df['day_of_week'] / 7)

    return df

print('[FEAT] Creating time features...')
train = create_time_features(train)
test = create_time_features(test)
print('[FEAT] Time features created. Train columns:', len(train.columns))

# ===== Cell 3b: Multi-Frequency Fourier + Vietnamese Holidays (TIP-008) =====
def add_fourier_features(df, date_col='Date'):
    """Add multi-harmonic Fourier features for better seasonality."""
    df = df.copy()
    doy = df[date_col].dt.dayofyear
    dow = df[date_col].dt.dayofweek
    month = df[date_col].dt.month

    # Yearly seasonality — 4 harmonics
    for k in range(1, 5):
        df[f'sin_year_h{k}'] = np.sin(2 * np.pi * k * doy / 365.25)
        df[f'cos_year_h{k}'] = np.cos(2 * np.pi * k * doy / 365.25)

    # Weekly seasonality — 3 harmonics
    for k in range(1, 4):
        df[f'sin_week_h{k}'] = np.sin(2 * np.pi * k * dow / 7)
        df[f'cos_week_h{k}'] = np.cos(2 * np.pi * k * dow / 7)

    # Monthly seasonality — 2 harmonics
    for k in range(1, 3):
        df[f'sin_month_h{k}'] = np.sin(2 * np.pi * k * month / 12)
        df[f'cos_month_h{k}'] = np.cos(2 * np.pi * k * month / 12)

    # Quarter cycle
    df['sin_quarter'] = np.sin(2 * np.pi * doy / 91.25)
    df['cos_quarter'] = np.cos(2 * np.pi * doy / 91.25)

    return df


def add_vietnamese_holidays(df, date_col='Date'):
    """Add Vietnamese holiday proximity features."""
    df = df.copy()
    dates = pd.to_datetime(df[date_col])

    # Tet dates by year
    tet_dates = {
        2012: '2012-01-23', 2013: '2013-02-10', 2014: '2014-01-31',
        2015: '2015-02-19', 2016: '2016-02-08', 2017: '2017-01-28',
        2018: '2018-02-16', 2019: '2019-02-05', 2020: '2020-01-25',
        2021: '2021-02-12', 2022: '2022-02-01', 2023: '2023-01-22',
        2024: '2024-02-10', 2025: '2025-01-29',
    }

    # Fixed holidays (month, day)
    fixed_holidays = [(1, 1), (4, 30), (5, 1), (9, 2), (12, 25), (11, 11), (10, 10)]

    # Initialize
    df['days_to_tet'] = 999
    df['days_after_tet'] = 999
    df['days_to_fixed_holiday'] = 999
    df['is_holiday_week'] = 0

    # Vectorized Tet calculation
    years = dates.dt.year
    tet_ts = years.map(lambda y: pd.Timestamp(tet_dates.get(y, tet_dates.get(y-1, '2023-01-22'))))
    df['days_to_tet'] = (tet_ts - dates).dt.days.clip(lower=0, upper=999)
    df['days_after_tet'] = (dates - tet_ts).dt.days.clip(lower=0, upper=999)

    # Fixed holidays - vectorized computation of min days to any fixed holiday
    df['days_to_fixed_holiday'] = 999
    # Determine year range to cover all possible holidays (including next year for early dates)
    min_year = dates.dt.year.min()
    max_year = dates.dt.year.max() + 1  # include next year
    years_range = range(min_year, max_year + 1)
    for m, d in fixed_holidays:
        # Create holiday dates for this month/day across years_range
        holiday_dates = pd.to_datetime([f'{y}-{m:02d}-{d:02d}' for y in years_range])
        # Compute absolute difference in days for each date to each holiday date
        # Using numpy broadcasting for efficiency
        diffs = np.abs((dates.values[:, None] - holiday_dates.values[None, :]).astype('timedelta64[D]'))
        # Convert to integer days
        diffs_days = diffs.astype(int)
        # For each date, find the minimum difference across all holiday dates (for this month/day)
        min_diffs = diffs_days.min(axis=1)
        # Update the overall minimum distance
        df['days_to_fixed_holiday'] = np.minimum(df['days_to_fixed_holiday'], min_diffs)

    # Derived features
    df['is_tet_pre_week']  = (df['days_to_tet'] <= 7).astype(int)
    df['is_tet_post_week'] = (df['days_after_tet'] <= 7).astype(int)
    df['is_tet_season']    = ((df['days_to_tet'] <= 14) | (df['days_after_tet'] <= 7)).astype(int)
    df['is_near_holiday']  = (df['days_to_fixed_holiday'] <= 3).astype(int)
    df['is_holiday_week']  = (df['days_to_fixed_holiday'] <= 7).astype(int)
    df['tet_proximity_score'] = np.exp(-0.5 * (df['days_to_tet'].clip(upper=30) / 7) ** 2)

    return df

print('[FEAT] Adding multi-frequency Fourier features...')
train = add_fourier_features(train)
test = add_fourier_features(test)

fourier_cols = [c for c in train.columns if any(pat in c for pat in ['sin_year', 'cos_year', 'sin_week', 'cos_week', 'sin_month_h', 'cos_month_h', 'sin_quarter', 'cos_quarter'])]
print(f'[FEAT] Fourier features added: {len(fourier_cols)}')

print('[FEAT] Adding Vietnamese holiday features...')
train = add_vietnamese_holidays(train)
test = add_vietnamese_holidays(test)

holiday_cols = ['days_to_tet', 'days_after_tet', 'days_to_fixed_holiday',
                'is_tet_pre_week', 'is_tet_post_week', 'is_tet_season',
                'is_near_holiday', 'is_holiday_week', 'tet_proximity_score']
print(f'[FEAT] Holiday features added: {len(holiday_cols)}')

# Store for later use in FEATURE_COLS
fourier_cols = fourier_cols
holiday_cols = holiday_cols

def _add_month_end_features(df, date_col='Date'):
    """
    Tạo features capture gradient month-end spike.
    Ngày 28-31 cao hơn 1.52x-1.94x so với baseline (ngày 10-20).
    """
    df = df.copy()
    day = pd.to_datetime(df[date_col]).dt.day
    days_in_month = pd.to_datetime(df[date_col]).dt.days_in_month

    # Số ngày còn lại đến cuối tháng (0 = ngày cuối, 1 = áp cuối, ...)
    df['days_to_month_end'] = days_in_month - day

    # Gradient features — càng gần cuối tháng càng cao
    df['is_month_end_zone']  = (df['days_to_month_end'] <= 3).astype(int)   # ngày 28-31
    df['is_pre_month_end']   = (df['days_to_month_end'] <= 6).astype(int)   # ngày 25-31
    df['month_end_progress'] = np.clip(1 - df['days_to_month_end'] / 10, 0, 1)  # smooth 0→1

    # Spike score: mô phỏng multiplier thực tế (1.0 → 1.94)
    # Từ data: multiplier ≈ 1 + 0.94 * exp(-0.3 * days_to_month_end)
    df['month_end_spike_score'] = 1 + 0.94 * np.exp(
        -0.3 * df['days_to_month_end'].clip(0, 15)
    )

    # Tương tác: cuối tháng + tháng cao điểm (tháng 8, 12, 3 có spike mạnh nhất)
    month = pd.to_datetime(df[date_col]).dt.month
    high_spike_months = month.isin([8, 12, 3, 1]).astype(int)
    df['month_end_x_peak_month'] = df['is_month_end_zone'] * high_spike_months

    return df

MONTH_END_COLS = [
    'days_to_month_end',
    'is_month_end_zone',
    'is_pre_month_end',
    'month_end_progress',
    'month_end_spike_score',
    'month_end_x_peak_month',
]

def _add_biennial_cogs_features(df, date_col='Date'):
    """
    Encode biennial COGS/Revenue ratio pattern phát hiện từ data:
    - Năm lẻ:  ratio ~0.903
    - Năm chẵn: ratio ~0.848
    Pattern nhất quán 10 năm liên tiếp.
    """
    df = df.copy()
    year = pd.to_datetime(df[date_col]).dt.year

    df['is_odd_year'] = (year % 2).astype(int)

    # Expected COGS ratio dựa trên biennial pattern
    df['expected_cogs_ratio'] = np.where(
        df['is_odd_year'] == 1,
        0.903,   # năm lẻ
        0.848    # năm chẵn
    )

    # Thêm monthly variation vào expected ratio
    # (từ data: tháng peak có COGS ratio thấp hơn vì revenue tăng mạnh hơn COGS)
    month = pd.to_datetime(df[date_col]).dt.month
    monthly_ratio_adj = pd.Series({
        1: +0.02, 2: +0.01, 3: 0.00,  4: -0.01, 5: -0.01, 6: -0.01,
        7:  0.00, 8:  0.00, 9:+0.01, 10: +0.01,11: +0.02,12: +0.02,
    }, name='ratio_adj')
    df['expected_cogs_ratio'] += month.map(monthly_ratio_adj).fillna(0)

    # Năm trong training (2012-2022) vs test (2023-2024) flag
    df['is_test_period'] = (year >= 2023).astype(int)

    return df

BIENNIAL_COLS = [
    'is_odd_year',
    'expected_cogs_ratio',
    'is_test_period',
]

print('[FEAT] Adding month-end spike features...')
train = _add_month_end_features(train)
test  = _add_month_end_features(test)

print('[FEAT] Adding biennial COGS features...')
train = _add_biennial_cogs_features(train)
test  = _add_biennial_cogs_features(test)

# ===== Cell 4 =====
def create_lag_features(df, target_cols, lags):
    """Create lag features for target columns."""
    df = df.copy()
    for target_col in target_cols:
        for lag in lags:
            df[f'{target_col}_lag_{lag}'] = df[target_col].shift(lag)
    return df

def create_rolling_features(df, target_cols, windows):
    """Create rolling statistics."""
    df = df.copy()
    for target_col in target_cols:
        for window in windows:
            df[f'{target_col}_rolling_mean_{window}'] = df[target_col].rolling(window=window).mean()
            df[f'{target_col}_rolling_std_{window}'] = df[target_col].rolling(window=window).std()
            df[f'{target_col}_rolling_min_{window}'] = df[target_col].rolling(window=window).min()
            df[f'{target_col}_rolling_max_{window}'] = df[target_col].rolling(window=window).max()
            df[f'{target_col}_rolling_median_{window}'] = df[target_col].rolling(window=window).median()
    return df

print('[FEAT] Creating lag features...')
lag_days = [1, 7, 14, 30, 60, 90, 180, 365]
train = create_lag_features(train, ['Revenue', 'COGS'], lag_days)

print('[FEAT] Creating rolling features...')
rolling_windows = [7, 14, 30, 60, 90]
train = create_rolling_features(train, ['Revenue', 'COGS'], rolling_windows)
print('[FEAT] Lag & rolling features created. Total columns:', len(train.columns))

# ===== Cell 5 =====
# Seasonal profile
print('[FEAT] Creating seasonal profile...')
monthly_avg = train.groupby('month')[['Revenue', 'COGS']].mean()
overall_avg_rev = train['Revenue'].mean()
monthly_avg['rev_seasonal_index'] = monthly_avg['Revenue'] / overall_avg_rev
monthly_avg['cogs_seasonal_index'] = monthly_avg['COGS'] / overall_avg_rev

train = train.merge(monthly_avg[['rev_seasonal_index', 'cogs_seasonal_index']],
                    left_on='month', right_index=True, how='left')
test = test.merge(monthly_avg[['rev_seasonal_index', 'cogs_seasonal_index']],
                  left_on='month', right_index=True, how='left')

# Promotion features
print('[FEAT] Creating promotion features...')
def count_active_promos(date, promos_df):
    active = promos_df[(promos_df['start_date'] <= date) & (promos_df['end_date'] >= date)]
    return len(active)

all_dates_train = train['Date'].unique()
promo_counts_train = {d: count_active_promos(d, promotions) for d in all_dates_train}
train['active_promos'] = train['Date'].map(promo_counts_train)

all_dates_test = test['Date'].unique()
promo_counts_test = {d: count_active_promos(d, promotions) for d in all_dates_test}
test['active_promos'] = test['Date'].map(promo_counts_test)

# Web traffic features
print('[FEAT] Creating web traffic features...')
web_daily = web_traffic.groupby('date').agg({
    'sessions': 'sum',
    'unique_visitors': 'sum',
    'page_views': 'sum',
    'bounce_rate': 'mean',
    'avg_session_duration_sec': 'mean'
}).reset_index()
web_daily.rename(columns={'date': 'Date'}, inplace=True)

train = train.merge(web_daily, on='Date', how='left')
test = test.merge(web_daily, on='Date', how='left')

web_cols = ['sessions', 'unique_visitors', 'page_views', 'bounce_rate', 'avg_session_duration_sec']
for col in web_cols:
    train[col] = train[col].fillna(train[col].median())
    test[col] = test[col].fillna(train[col].median())

print('[FEAT] Feature engineering complete. Train shape:', train.shape)

# ===== Cell 5b: Auxiliary features from additional tables (TIP-002) =====
print('[FEAT] Creating auxiliary features from additional tables...')

# Save original columns before merges
original_cols = list(train.columns)

# Prepare date range for alignment
all_dates = pd.concat([train[['Date']], test[['Date']]]).drop_duplicates()

# ---- Pre-step: Daily orders from orders table (needed for return_rate) ----
if orders is not None and 'order_date' in orders.columns:
    try:
        orders_daily = orders.groupby('order_date').size().reset_index(name='daily_orders')
        orders_daily = orders_daily.rename(columns={'order_date':'Date'})
        train = train.merge(orders_daily, on='Date', how='left')
        test  = test.merge(orders_daily, on='Date', how='left')
        print(f'[FEAT] Added daily_orders from orders table')
    except Exception as e:
        print(f'[WARN] Daily orders aggregation failed: {e}')

# ---- A. ORDER ITEMS: Category mix, avg price ----
if order_items is not None and 'order_id' in order_items.columns and 'order_date' in orders.columns:
    try:
        oi = order_items.merge(
            orders[['order_id','order_date']].rename(columns={'order_date':'Date'}),
            on='order_id', how='left'
        )
        # Aggregate theo ngày
        oi_daily = oi.groupby('Date').agg(
            daily_items_sold   = ('quantity', 'sum'),
            avg_item_price     = ('unit_price', 'mean'),
            unique_products    = ('product_id', 'nunique'),
        ).reset_index()
        train = train.merge(oi_daily, on='Date', how='left')
        test  = test.merge(oi_daily, on='Date', how='left')

        # Category quantity pivot — top categories
        if 'category' in oi.columns:
            cat_pivot = oi.groupby(['Date','category'])['quantity'].sum().unstack(fill_value=0)
            cat_pivot.columns = [f'cat_{c}_qty' for c in cat_pivot.columns]
            cat_pivot = cat_pivot.reset_index()
            train = train.merge(cat_pivot, on='Date', how='left')
            test  = test.merge(cat_pivot, on='Date', how='left')
            print(f'[FEAT] Added category features: {len(cat_pivot.columns)-1} categories')
    except Exception as e:
        print(f'[WARN] Order items processing failed: {e}')

# ---- B. CUSTOMERS: New customers per day ----
if customers is not None:
    # Detect date column dynamically
    date_col = None
    for col in ['registration_date', 'signup_date']:
        if col in customers.columns:
            date_col = col
            break
    # Fallback: look for any date-like column
    if date_col is None:
        for col in customers.columns:
            if 'date' in col.lower() or 'time' in col.lower():
                date_col = col
                break

    if date_col:
        try:
            new_cust_daily = customers.groupby(date_col).agg(
                new_customers = ('customer_id', 'count') if 'customer_id' in customers.columns else (customers.columns[0], 'count')
            ).reset_index().rename(columns={date_col:'Date'})
            train = train.merge(new_cust_daily, on='Date', how='left')
            test  = test.merge(new_cust_daily, on='Date', how='left')
        except Exception as e:
            print(f'[WARN] Customers processing failed: {e}')

# ---- C. RETURNS: Daily return count, return rate ----
if returns is not None:
    # Detect date column
    date_col = None
    for col in ['return_date', 'returnDate', 'date_returned']:
        if col in returns.columns:
            date_col = col
            break
    if date_col is None:
        for col in returns.columns:
            if 'date' in col.lower():
                date_col = col
                break

    if date_col:
        try:
            ret_daily = returns.groupby(date_col).agg(
                daily_returns = ('return_id' if 'return_id' in returns.columns else returns.columns[0], 'count')
            ).reset_index().rename(columns={date_col:'Date'})
            train = train.merge(ret_daily, on='Date', how='left')
            test  = test.merge(ret_daily, on='Date', how='left')
            # Return rate = returns / orders
            for df in [train, test]:
                if 'daily_orders' in df.columns:
                    df['return_rate'] = df['daily_returns'] / (df['daily_orders'] + 1)
        except Exception as e:
            print(f'[WARN] Returns processing failed: {e}')

# ---- D. REVIEWS: Daily avg rating, review volume ----
if reviews is not None:
    # Detect date column
    date_col = None
    for col in ['review_date', 'reviewDate', 'date_reviewed']:
        if col in reviews.columns:
            date_col = col
            break
    if date_col is None:
        for col in reviews.columns:
            if 'date' in col.lower():
                date_col = col
                break

    if date_col:
        try:
            # Detect rating column
            rating_col = 'rating' if 'rating' in reviews.columns else None
            if rating_col is None:
                # Find first numeric column
                for col in reviews.select_dtypes('number').columns:
                    if col != date_col:
                        rating_col = col
                        break
            if rating_col:
                rev_daily = reviews.groupby(date_col).agg(
                    avg_rating    = (rating_col, 'mean'),
                    review_volume = (rating_col, 'count')
                ).reset_index().rename(columns={date_col:'Date'})
                train = train.merge(rev_daily, on='Date', how='left')
                test  = test.merge(rev_daily, on='Date', how='left')
        except Exception as e:
            print(f'[WARN] Reviews processing failed: {e}')

# ---- E. PAYMENTS: Payment amount ----
if payments is not None:
    # Detect date column
    date_col = None
    for col in ['payment_date', 'paymentDate', 'date']:
        if col in payments.columns:
            date_col = col
            break
    if date_col is None:
        for col in payments.columns:
            if 'date' in col.lower():
                date_col = col
                break

    if date_col:
        try:
            pay_agg = payments.groupby(date_col).agg(
                daily_payment_amount = ('amount', 'sum') if 'amount' in payments.columns else (payments.select_dtypes('number').columns[0] if len(payments.select_dtypes('number').columns) > 0 else payments.columns[1], 'sum'),
            ).reset_index().rename(columns={date_col:'Date'})
            train = train.merge(pay_agg, on='Date', how='left')
            test  = test.merge(pay_agg, on='Date', how='left')
        except Exception as e:
            print(f'[WARN] Payments processing failed: {e}')

# ---- F. SHIPMENTS: Avg delivery time, daily shipments ----
if shipments is not None:
    # Detect date column
    date_col = None
    for col in ['ship_date', 'shipDate', 'shipped_date']:
        if col in shipments.columns:
            date_col = col
            break
    if date_col is None:
        for col in shipments.columns:
            if 'date' in col.lower() and 'delivery' not in col.lower():
                date_col = col
                break

    if date_col:
        try:
            if 'delivery_date' in shipments.columns or 'deliveryDate' in shipments.columns:
                delivery_col = 'delivery_date' if 'delivery_date' in shipments.columns else 'deliveryDate'
                shipments['delivery_days'] = (
                    shipments[delivery_col] - shipments[date_col]
                ).dt.days.clip(0, 60)
            ship_daily = shipments.groupby(date_col).agg(
                avg_delivery_days = ('delivery_days', 'mean') if 'delivery_days' in shipments.columns else (shipments.select_dtypes('number').columns[0] if len(shipments.select_dtypes('number').columns) > 0 else shipments.columns[0], 'mean'),
                daily_shipments   = (shipments.columns[0], 'count')
            ).reset_index().rename(columns={date_col:'Date'})
            train = train.merge(ship_daily, on='Date', how='left')
            test  = test.merge(ship_daily, on='Date', how='left')
        except Exception as e:
            print(f'[WARN] Shipments processing failed: {e}')

# ---- G. GEOGRAPHY: (placeholder - would need a date column) ----
if geography is not None:
    print(f'[FEAT] Geography table found with columns: {list(geography.columns)}')
    # Would need a date column or aggregation strategy

# Fill NaN for all new columns with median from train
new_cols = [c for c in train.columns if c not in original_cols]
print(f'[FEAT] Filling {len(new_cols)} new auxiliary columns...')
for col in new_cols:
    median_val = train[col].median()
    train[col] = train[col].fillna(median_val)
    test[col]  = test[col].fillna(median_val)

print(f'[FEAT] Auxiliary features added. New columns: {len(new_cols)}')
print('[FEAT] Train shape after aux:', train.shape)

# ===== Cell 6 =====
# Enhanced features: Interaction and trend features using lagged values to prevent leakage
print('[FEAT] Creating interaction features...')

# Revenue/COGS ratio trend
train['rev_cogs_ratio'] = train['Revenue'] / (train['COGS'] + 1)
train['rev_cogs_ratio_lag_7'] = train['rev_cogs_ratio'].shift(7)
train['rev_cogs_ratio_lag_30'] = train['rev_cogs_ratio'].shift(30)

# Rolling volatility
train['Revenue_rolling_cv_30'] = train['Revenue_rolling_std_30'] / (train['Revenue_rolling_mean_30'] + 1)
train['COGS_rolling_cv_30'] = train['COGS_rolling_std_30'] / (train['COGS_rolling_mean_30'] + 1)

# Momentum features
train['Revenue_momentum_7'] = train['Revenue'] / (train['Revenue_lag_7'] + 1)
train['COGS_momentum_7'] = train['COGS'] / (train['COGS_lag_7'] + 1)

print('[FEAT] Interaction features created')

# ===== Cell 7 =====
# Define feature columns
FEATURE_COLS = [
    # Time features
    'year', 'month', 'day', 'day_of_week', 'day_of_year', 'quarter',
    'week_of_year', 'is_weekend', 'is_month_start', 'is_month_end',
    'sin_day', 'cos_day', 'sin_month', 'cos_month', 'sin_dow', 'cos_dow',

    # Lag features
    'Revenue_lag_1', 'Revenue_lag_7', 'Revenue_lag_14', 'Revenue_lag_30',
    'Revenue_lag_60', 'Revenue_lag_90', 'Revenue_lag_180', 'Revenue_lag_365',
    'COGS_lag_1', 'COGS_lag_7', 'COGS_lag_14', 'COGS_lag_30',
    'COGS_lag_60', 'COGS_lag_90', 'COGS_lag_180', 'COGS_lag_365',

    # Rolling features
    'Revenue_rolling_mean_7', 'Revenue_rolling_std_7',
    'Revenue_rolling_mean_14', 'Revenue_rolling_std_14',
    'Revenue_rolling_mean_30', 'Revenue_rolling_std_30',
    'Revenue_rolling_mean_60', 'Revenue_rolling_std_60',
    'Revenue_rolling_mean_90', 'Revenue_rolling_std_90',
    'COGS_rolling_mean_7', 'COGS_rolling_std_7',
    'COGS_rolling_mean_14', 'COGS_rolling_std_14',
    'COGS_rolling_mean_30', 'COGS_rolling_std_30',

    # Seasonal
    'rev_seasonal_index', 'cogs_seasonal_index',

    # External
    'active_promos',
    'sessions', 'unique_visitors', 'page_views', 'bounce_rate', 'avg_session_duration_sec',

    # New interaction features
    'rev_cogs_ratio_lag_7', 'rev_cogs_ratio_lag_30',
    'Revenue_rolling_cv_30', 'COGS_rolling_cv_30',
    'Revenue_momentum_7', 'COGS_momentum_7',

    # Auxiliary features (TIP-002)
    'daily_items_sold', 'avg_item_price', 'unique_products',
    'new_customers', 'daily_returns', 'return_rate',
    'avg_rating', 'review_volume',
    'daily_payment_amount',
    'avg_delivery_days', 'daily_shipments',
]

# Keep only features that exist
FEATURE_COLS = [col for col in FEATURE_COLS if col in train.columns]

# Add category quantity columns dynamically
cat_cols = [c for c in train.columns if c.startswith('cat_') and c.endswith('_qty')]
FEATURE_COLS.extend([c for c in cat_cols if c not in FEATURE_COLS])

# Add Fourier + Holiday features from Cell 3b
if 'fourier_cols' in locals():
    FEATURE_COLS.extend([c for c in fourier_cols if c in train.columns and c not in FEATURE_COLS])
if 'holiday_cols' in locals():
    FEATURE_COLS.extend([c for c in holiday_cols if c in train.columns and c not in FEATURE_COLS])

new_cols = MONTH_END_COLS + BIENNIAL_COLS
FEATURE_COLS.extend([c for c in new_cols if c in train.columns and c not in FEATURE_COLS])

print('[FEAT] Number of features:', len(FEATURE_COLS))

# ===== Cell 7b: Target Transformation Config (TIP-005) =====
USE_LOG_TRANSFORM = True

def transform_target(y):
    """Transform targets to log-space."""
    if USE_LOG_TRANSFORM:
        return np.log1p(y)
    return y

def inverse_transform(y_log):
    """Inverse transform from log-space to original."""
    if USE_LOG_TRANSFORM:
        return np.expm1(y_log)
    return y_log

print(f'[TRANSFORM] Log transform: {"ENABLED" if USE_LOG_TRANSFORM else "DISABLED"}')

# ===== Cell 7c: COGS Ratio Target (TIP-006) =====
USE_RATIO_COGS = True

# Drop rows with NaN (from lag/rolling)
train_clean = train.dropna(subset=FEATURE_COLS + ['Revenue', 'COGS']).copy()
print('[FEAT] Train shape after clean:', train_clean.shape)

# Compute ratio target
train_clean['cogs_ratio'] = train_clean['COGS'] / (train_clean['Revenue'] + 1)
# Winsorize
train_clean['cogs_ratio'] = train_clean['cogs_ratio'].clip(0.5, 0.99)

ratio_mean = train_clean['cogs_ratio'].mean()
ratio_std = train_clean['cogs_ratio'].std()
print(f'[RATIO] COGS/Revenue ratio: mean={ratio_mean:.4f}, std={ratio_std:.4f}')
print(f'[RATIO] Range: [{train_clean["cogs_ratio"].min():.4f}, {train_clean["cogs_ratio"].max():.4f}]')
print(f'[RATIO] Joint COGS modeling: {"ENABLED" if USE_RATIO_COGS else "DISABLED"}')

# ===== Cell 8 =====
# Feature Selection — Mutual Information (TIP-004)
from sklearn.feature_selection import mutual_info_regression

print('[SELECT] Computing Mutual Information scores...')

# Prepare X (fill NaN for MI)
X_sel = train_clean[FEATURE_COLS].copy()
for col in X_sel.columns:
    X_sel[col] = X_sel[col].fillna(X_sel[col].median())

# Mutual Information for Revenue
mi_rev = mutual_info_regression(
    X_sel, train_clean['Revenue'],
    discrete_features=False,
    random_state=RANDOM_SEED,
    n_neighbors=3  # faster
)
mi_rev_series = pd.Series(mi_rev, index=FEATURE_COLS)

# Mutual Information for COGS
mi_cogs = mutual_info_regression(
    X_sel, train_clean['COGS'],
    discrete_features=False,
    random_state=RANDOM_SEED,
    n_neighbors=3
)
mi_cogs_series = pd.Series(mi_cogs, index=FEATURE_COLS)

# Variance filter: remove zero-variance features
feat_var = X_sel.var()
low_var_cols = feat_var[feat_var < 1e-10].index.tolist()
if low_var_cols:
    print(f'[SELECT] Dropping {len(low_var_cols)} zero-variance features')

# Feature categories to always keep (critical for time series)
always_keep_patterns = ['_lag_', '_rolling_', '_momentum_', 'seasonal_index', 'rev_cogs_ratio']
always_keep = [f for f in FEATURE_COLS if any(pat in f for pat in always_keep_patterns)]
always_keep = [f for f in always_keep if f not in low_var_cols]

# MI threshold for remaining features (lower than Pearson to keep more)
mi_threshold = 0.01

# Select by MI, excluding always_keep
other_rev  = mi_rev_series[~mi_rev_series.index.isin(always_keep)]
other_cogs = mi_cogs_series[~mi_cogs_series.index.isin(always_keep)]

selected_by_mi_rev  = other_rev[other_rev > mi_threshold].index.tolist()
selected_by_mi_cogs = other_cogs[other_cogs > mi_threshold].index.tolist()

# Combine
selected_rev  = list(set(always_keep + selected_by_mi_rev))
selected_cogs = list(set(always_keep + selected_by_mi_cogs))

# Preserve original order
selected_rev  = [f for f in FEATURE_COLS if f in selected_rev]
selected_cogs = [f for f in FEATURE_COLS if f in selected_cogs]

print(f'[SELECT] Selected {len(selected_rev)} features for Revenue (was 62)')
print(f'[SELECT] Selected {len(selected_cogs)} features for COGS (was 62)')

# Show top MI features
top_mi = mi_rev_series[mi_rev_series.index.isin(selected_rev)].sort_values(ascending=False).head(15)
print('\n[SELECT] Top 15 MI features (Revenue):')
print(top_mi.to_string())

# ===== Cell 9 =====
# Time Series Cross-Validation
from sklearn.model_selection import TimeSeriesSplit

tscv = TimeSeriesSplit(n_splits=5, test_size=365, gap=30)
print('[CV] Time Series CV configured: 5 folds, test_size=365, gap=30')

# ===== Cell 10 =====
# Model imports
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

try:
    import lightgbm as lgb
    LIGHTGBM_AVAILABLE = True
except ImportError:
    LIGHTGBM_AVAILABLE = False
    print('[WARN] LightGBM not available')

try:
    import xgboost as xgb
    XGBOOST_AVAILABLE = True
except ImportError:
    XGBOOST_AVAILABLE = False
    print('[WARN] XGBoost not available')

try:
    import catboost as cb
    CATBOOST_AVAILABLE = True
except ImportError:
    CATBOOST_AVAILABLE = False
    print('[WARN] CatBoost not available')

from sklearn.ensemble import GradientBoostingRegressor

# Optuna for hyperparameter tuning
try:
    import optuna
    optuna.logging.set_verbosity(optuna.logging.WARNING)
    OPTUNA_AVAILABLE = True
except ImportError:
    OPTUNA_AVAILABLE = False
    print('[WARN] Optuna not available — using default params')

print('[MODEL] Model libraries loaded')

# ===== Cell 10b: Optuna Hyperparameter Tuning (TIP-003) =====
OPTUNA_TRIALS = 30

best_lgb_params = None  # will be set by Optuna or fallback

if OPTUNA_AVAILABLE and LIGHTGBM_AVAILABLE:
    print('[OPTUNA] Starting hyperparameter search (using last CV fold)...')
    try:
        # Use last fold for tuning (nearest to test)
        splits_list = list(tscv.split(train_clean))
        tune_train_idx, tune_val_idx = splits_list[-1]
        X_tune_tr = train_clean.iloc[tune_train_idx][selected_rev]
        y_tune_tr = train_clean.iloc[tune_train_idx]['Revenue']
        X_tune_val = train_clean.iloc[tune_val_idx][selected_rev]
        y_tune_val = train_clean.iloc[tune_val_idx]['Revenue']

        def objective_lgb(trial):
            params = {
                'objective': 'regression',
                'metric': 'mae',
                'boosting_type': 'gbdt',
                'verbose': -1,
                'seed': RANDOM_SEED,
                'n_estimators': trial.suggest_int('n_estimators', 300, 2000),
                'num_leaves': trial.suggest_int('num_leaves', 31, 255),
                'max_depth': trial.suggest_int('max_depth', 4, 12),
                'learning_rate': trial.suggest_float('learning_rate', 0.01, 0.15, log=True),
                'feature_fraction': trial.suggest_float('feature_fraction', 0.5, 1.0),
                'bagging_fraction': trial.suggest_float('bagging_fraction', 0.5, 1.0),
                'bagging_freq': trial.suggest_int('bagging_freq', 1, 10),
                'min_child_samples': trial.suggest_int('min_child_samples', 5, 100),
                'reg_alpha': trial.suggest_float('reg_alpha', 1e-8, 10.0, log=True),
                'reg_lambda': trial.suggest_float('reg_lambda', 1e-8, 10.0, log=True),
            }
            model = lgb.LGBMRegressor(**params)
            model.fit(X_tune_tr, y_tune_tr,
                      eval_set=[(X_tune_val, y_tune_val)],
                      callbacks=[lgb.early_stopping(30, verbose=False),
                                 lgb.log_evaluation(0)])
            pred = model.predict(X_tune_val)
            return mean_absolute_error(y_tune_val, pred)

        study = optuna.create_study(direction='minimize')
        study.optimize(objective_lgb, n_trials=OPTUNA_TRIALS, show_progress_bar=False)

        best_lgb_params = study.best_params
        best_lgb_params.update({
            'objective': 'regression',
            'metric': 'mae',
            'boosting_type': 'gbdt',
            'verbose': -1,
            'seed': RANDOM_SEED
        })
        print(f'[OPTUNA] Best LGB MAE: {study.best_value:,.0f}')
        print(f'[OPTUNA] Best params: num_leaves={best_lgb_params.get("num_leaves")}, lr={best_lgb_params.get("learning_rate"):.4f}')
    except Exception as e:
        print(f'[OPTUNA] Tuning failed: {e}')
        best_lgb_params = None

# Fallback params if Optuna failed/unavailable
if best_lgb_params is None:
    best_lgb_params = {
        'objective': 'regression', 'metric': 'mae', 'boosting_type': 'gbdt',
        'num_leaves': 127, 'max_depth': 8, 'learning_rate': 0.03,
        'feature_fraction': 0.7, 'bagging_fraction': 0.7, 'bagging_freq': 5,
        'min_child_samples': 20, 'reg_alpha': 0.1, 'reg_lambda': 0.1,
        'verbose': -1, 'seed': RANDOM_SEED, 'n_estimators': 1500,
    }
    print('[OPTUNA] Using improved default params')

# ===== Cell 11 =====
# Cross-validation function
def evaluate_cv(y_true, y_pred):
    mae = mean_absolute_error(y_true, y_pred)
    rmse = np.sqrt(mean_squared_error(y_true, y_pred))
    r2 = r2_score(y_true, y_pred)
    return {'mae': mae, 'rmse': rmse, 'r2': r2}

# Store CV results
cv_results_rev = []
cv_results_cogs = []

print('[CV] Starting cross-validation...')

for fold, (train_idx, val_idx) in enumerate(tscv.split(train_clean)):
    print(f'[CV] Fold {fold+1}/5...')
    fold_train = train_clean.iloc[train_idx]
    fold_val = train_clean.iloc[val_idx]

    X_train = fold_train[selected_rev]
    y_train_rev_raw = fold_train['Revenue']
    y_train_cogs_raw = fold_train['COGS']
    y_train_rev = transform_target(y_train_rev_raw)
    y_train_cogs = transform_target(y_train_cogs_raw)

    X_val = fold_val[selected_rev]
    y_val_rev_raw = fold_val['Revenue']
    y_val_cogs_raw = fold_val['COGS']
    y_val_rev = transform_target(y_val_rev_raw)
    y_val_cogs = transform_target(y_val_cogs_raw)

    fold_scores = {'fold': fold+1}

    # LightGBM
    if LIGHTGBM_AVAILABLE:
        lgb_params = best_lgb_params.copy()

        model_rev = lgb.LGBMRegressor(**lgb_params)
        model_rev.fit(X_train, y_train_rev,
                      eval_set=[(X_val, y_val_rev)],
                      callbacks=[lgb.early_stopping(50), lgb.log_evaluation(0)])

        model_cogs = lgb.LGBMRegressor(**lgb_params)
        model_cogs.fit(X_train, y_train_cogs,
                      eval_set=[(X_val, y_val_cogs)],
                      callbacks=[lgb.early_stopping(50), lgb.log_evaluation(0)])

        pred_rev = inverse_transform(model_rev.predict(X_val))
        pred_cogs = inverse_transform(model_cogs.predict(X_val))

        scores_rev = evaluate_cv(y_val_rev_raw, pred_rev)
        scores_cogs = evaluate_cv(y_val_cogs_raw, pred_cogs)

        fold_scores['lgb_rev_mae'] = scores_rev['mae']
        fold_scores['lgb_rev_rmse'] = scores_rev['rmse']
        fold_scores['lgb_rev_r2'] = scores_rev['r2']
        fold_scores['lgb_cogs_mae'] = scores_cogs['mae']
        fold_scores['lgb_cogs_rmse'] = scores_cogs['rmse']
        fold_scores['lgb_cogs_r2'] = scores_cogs['r2']

        cv_results_rev.append(scores_rev)
        cv_results_cogs.append(scores_cogs)

        # TIP-006: Joint COGS ratio modeling
        if USE_RATIO_COGS:
            # Prepare ratio target
            y_train_ratio = train_clean.iloc[train_idx]['cogs_ratio']
            y_val_ratio = train_clean.iloc[val_idx]['cogs_ratio']

            if USE_LOG_TRANSFORM:
                y_train_ratio_t = np.log(y_train_ratio + 1e-8)
                y_val_ratio_t = np.log(y_val_ratio + 1e-8)
            else:
                y_train_ratio_t = y_train_ratio
                y_val_ratio_t = y_val_ratio

            # Add predicted revenue as feature
            X_train_ratio = X_train.copy()
            X_train_ratio['predicted_revenue'] = model_rev.predict(X_train)  # OOF predictions (log scale)
            X_val_ratio = X_val.copy()
            X_val_ratio['predicted_revenue'] = pred_rev  # already inverse transformed

            # Train ratio model
            model_ratio = lgb.LGBMRegressor(**best_lgb_params)
            model_ratio.fit(X_train_ratio, y_train_ratio_t)

            pred_ratio_log = model_ratio.predict(X_val_ratio)
            if USE_LOG_TRANSFORM:
                pred_ratio = np.exp(pred_ratio_log)
            else:
                pred_ratio = pred_ratio_log
            pred_ratio = np.clip(pred_ratio, 0.5, 0.99)

            # COGS from ratio
            pred_cogs_from_ratio = pred_ratio * pred_rev

            # Compare MAE
            mae_ratio = mean_absolute_error(y_val_cogs_raw, pred_cogs_from_ratio)
            mae_direct = scores_cogs['mae']
            print(f'  [RATIO] COGS MAE — direct: {mae_direct:,.0f} | ratio: {mae_ratio:,.0f}')

            # Store for later decision
            if 'ratio_mae_vals' not in locals():
                ratio_mae_vals = []
            ratio_mae_vals.append(mae_ratio < mae_direct)

    # XGBoost - Fixed: No early_stopping_rounds in fit()
    if XGBOOST_AVAILABLE:
        xgb_params = {
            'objective': 'reg:squarederror',
            'eval_metric': 'mae',
            'learning_rate': 0.05,
            'max_depth': 6,
            'subsample': 0.8,
            'colsample_bytree': 0.8,
            'seed': RANDOM_SEED,
            'n_estimators': 1000,
        }

        model_rev_xgb = xgb.XGBRegressor(**xgb_params)
        model_rev_xgb.fit(X_train, y_train_rev,
                          eval_set=[(X_val, y_val_rev)],
                          verbose=False)

        model_cogs_xgb = xgb.XGBRegressor(**xgb_params)
        model_cogs_xgb.fit(X_train, y_train_cogs,
                           eval_set=[(X_val, y_val_cogs)],
                           verbose=False)

        pred_rev_xgb = inverse_transform(model_rev_xgb.predict(X_val))
        pred_cogs_xgb = inverse_transform(model_cogs_xgb.predict(X_val))

        # Check if we have this model in results
        if 'xgb_rev_mae' not in fold_scores:
            xgb_scores_rev = evaluate_cv(y_val_rev_raw, pred_rev_xgb)
            xgb_scores_cogs = evaluate_cv(y_val_cogs_raw, pred_cogs_xgb)
            fold_scores['xgb_rev_mae'] = xgb_scores_rev['mae']
            fold_scores['xgb_rev_rmse'] = xgb_scores_rev['rmse']
            fold_scores['xgb_rev_r2'] = xgb_scores_rev['r2']
            fold_scores['xgb_cogs_mae'] = xgb_scores_cogs['mae']
            fold_scores['xgb_cogs_rmse'] = xgb_scores_cogs['rmse']
            fold_scores['xgb_cogs_r2'] = xgb_scores_cogs['r2']

    # CatBoost
    if CATBOOST_AVAILABLE:
        cb_params = {
            'loss_function': 'MAE',
            'depth': 6,
            'learning_rate': 0.05,
            'subsample': 0.8,
            'random_seed': RANDOM_SEED,
            'n_estimators': 1000,
            'verbose': False,
        }

        model_rev_cb = cb.CatBoostRegressor(**cb_params)
        model_rev_cb.fit(X_train, y_train_rev,
                         eval_set=(X_val, y_val_rev),
                         early_stopping_rounds=50)

        model_cogs_cb = cb.CatBoostRegressor(**cb_params)
        model_cogs_cb.fit(X_train, y_train_cogs,
                          eval_set=(X_val, y_val_cogs),
                          early_stopping_rounds=50)

        pred_rev_cb = inverse_transform(model_rev_cb.predict(X_val))
        pred_cogs_cb = inverse_transform(model_cogs_cb.predict(X_val))

        if 'cb_rev_mae' not in fold_scores:
            cb_scores_rev = evaluate_cv(y_val_rev_raw, pred_rev_cb)
            cb_scores_cogs = evaluate_cv(y_val_cogs_raw, pred_cogs_cb)
            fold_scores['cb_rev_mae'] = cb_scores_rev['mae']
            fold_scores['cb_rev_rmse'] = cb_scores_rev['rmse']
            fold_scores['cb_rev_r2'] = cb_scores_rev['r2']
            fold_scores['cb_cogs_mae'] = cb_scores_cogs['mae']
            fold_scores['cb_cogs_rmse'] = cb_scores_cogs['rmse']
            fold_scores['cb_cogs_r2'] = cb_scores_cogs['r2']

    cv_results_rev.append(fold_scores)
    print(f'[CV] Fold {fold+1} complete')

print('[CV] Cross-validation complete!')

# ===== Cell 12 =====
# Train final models on all data with ensemble
print('\n[TRAIN] Training final models on full dataset...')

X_final = train_clean[selected_rev]
y_final_rev = transform_target(train_clean['Revenue'])
y_final_cogs = transform_target(train_clean['COGS'])

models_rev = {}
models_cogs = {}

# LightGBM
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

    print('[TRAIN] Training LightGBM...')
    lgb_params = best_lgb_params.copy()
    models_rev['lgb'] = lgb.LGBMRegressor(**lgb_params)
    models_rev['lgb'].fit(X_final, y_final_rev)

    models_cogs['lgb'] = lgb.LGBMRegressor(**lgb_params)
    models_cogs['lgb'].fit(X_final, y_final_cogs)

# XGBoost (fixed)
if XGBOOST_AVAILABLE:
    xgb_params = {
        'objective': 'reg:squarederror',
        'eval_metric': 'mae',
        'learning_rate': 0.05,
        'max_depth': 6,
        'subsample': 0.8,
        'colsample_bytree': 0.8,
        'seed': RANDOM_SEED,
        'n_estimators': 1000,
    }

    print('[TRAIN] Training XGBoost...')
    models_rev['xgb'] = xgb.XGBRegressor(**xgb_params)
    models_rev['xgb'].fit(X_final, y_final_rev)

    models_cogs['xgb'] = xgb.XGBRegressor(**xgb_params)
    models_cogs['xgb'].fit(X_final, y_final_cogs)

# GradientBoosting (always available)
print('[TRAIN] Training GradientBoosting...')
models_rev['gbr'] = GradientBoostingRegressor(
    n_estimators=500, max_depth=6, learning_rate=0.05,
    subsample=0.8, random_state=RANDOM_SEED
)
models_rev['gbr'].fit(X_final, y_final_rev)

models_cogs['gbr'] = GradientBoostingRegressor(
    n_estimators=500, max_depth=6, learning_rate=0.05,
    subsample=0.8, random_state=RANDOM_SEED
)
models_cogs['gbr'].fit(X_final, y_final_cogs)

print('[TRAIN] All base models trained!')

# TIP-006: Train COGS ratio model if enabled
if USE_RATIO_COGS:
    print('[TRAIN] Training COGS ratio model...')
    # Use predicted revenue from LGB as feature (or fallback to other model)
    rev_preds = None
    if 'lgb' in models_rev:
        rev_preds = models_rev['lgb'].predict(X_final)
    elif 'xgb' in models_rev:
        rev_preds = models_rev['xgb'].predict(X_final)
    else:
        rev_preds = np.mean([models_rev[m].predict(X_final) for m in models_rev], axis=0)

    # Inverse transform if log transform used
    if USE_LOG_TRANSFORM:
        rev_preds = inverse_transform(rev_preds)

    X_ratio_final = X_final.copy()
    X_ratio_final['predicted_revenue'] = rev_preds

    y_ratio_final = train_clean.loc[X_final.index, 'cogs_ratio']
    if USE_LOG_TRANSFORM:
        y_ratio_final_t = np.log(y_ratio_final + 1e-8)
    else:
        y_ratio_final_t = y_ratio_final

    model_ratio_final = lgb.LGBMRegressor(**best_lgb_params) if LIGHTGBM_AVAILABLE else GradientBoostingRegressor(n_estimators=300)
    model_ratio_final.fit(X_ratio_final, y_ratio_final_t)
    print('[TRAIN] COGS ratio model trained!')

print('[TRAIN] All models trained!')

# ===== Cell 13 =====
# Stacking Ensemble with Ridge meta-learner (TIP-003)
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler

print('\n[STACK] Building stacking ensemble...')

# Determine available models
available_models = []
if LIGHTGBM_AVAILABLE: available_models.append('lgb')
if XGBOOST_AVAILABLE: available_models.append('xgb')
available_models.append('gbr')  # always available

# Storage for OOF predictions
oof_by_model_rev = {m: np.zeros(len(train_clean)) for m in available_models}
oof_by_model_cogs = {m: np.zeros(len(train_clean)) for m in available_models}

# Re-run CV to collect OOF predictions using best_lgb_params (with transform)
print('[STACK] Generating OOF predictions from CV...')
for fold, (tr_idx, val_idx) in enumerate(tscv.split(train_clean)):
    Xtr = train_clean.iloc[tr_idx][selected_rev]
    ytr_r = transform_target(train_clean.iloc[tr_idx]['Revenue'])
    ytr_c = transform_target(train_clean.iloc[tr_idx]['COGS'])
    Xval = train_clean.iloc[val_idx][selected_rev]

    if LIGHTGBM_AVAILABLE:
        _m_r = lgb.LGBMRegressor(**best_lgb_params)
        _m_r.fit(Xtr, ytr_r,
                 eval_set=[(Xval, transform_target(train_clean.iloc[val_idx]['Revenue']))],
                 callbacks=[lgb.early_stopping(30, verbose=False), lgb.log_evaluation(0)])
        oof_by_model_rev['lgb'][val_idx] = inverse_transform(_m_r.predict(Xval))

        _m_c = lgb.LGBMRegressor(**best_lgb_params)
        _m_c.fit(Xtr, ytr_c,
                 eval_set=[(Xval, transform_target(train_clean.iloc[val_idx]['COGS']))],
                 callbacks=[lgb.early_stopping(30, verbose=False), lgb.log_evaluation(0)])
        oof_by_model_cogs['lgb'][val_idx] = inverse_transform(_m_c.predict(Xval))

    if XGBOOST_AVAILABLE:
        _xr = xgb.XGBRegressor(**xgb_params)
        _xr.fit(Xtr, ytr_r, eval_set=[(Xval, transform_target(train_clean.iloc[val_idx]['Revenue']))], verbose=False)
        oof_by_model_rev['xgb'][val_idx] = inverse_transform(_xr.predict(Xval))

        _xc = xgb.XGBRegressor(**xgb_params)
        _xc.fit(Xtr, ytr_c, eval_set=[(Xval, transform_target(train_clean.iloc[val_idx]['COGS']))], verbose=False)
        oof_by_model_cogs['xgb'][val_idx] = inverse_transform(_xc.predict(Xval))

    _gr = GradientBoostingRegressor(n_estimators=300, max_depth=5,
                                     learning_rate=0.05, subsample=0.8,
                                     random_state=RANDOM_SEED)
    _gr.fit(Xtr, ytr_r)
    oof_by_model_rev['gbr'][val_idx] = inverse_transform(_gr.predict(Xval))

    _gc = GradientBoostingRegressor(n_estimators=300, max_depth=5,
                                     learning_rate=0.05, subsample=0.8,
                                     random_state=RANDOM_SEED)
    _gc.fit(Xtr, ytr_c)
    oof_by_model_cogs['gbr'][val_idx] = inverse_transform(_gc.predict(Xval))

    print(f'[STACK] OOF Fold {fold+1}/5 complete')

# Build meta-feature matrix (filter out any rows with all zeros)
meta_X_rev = np.column_stack([oof_by_model_rev[m] for m in available_models])
meta_X_cogs = np.column_stack([oof_by_model_cogs[m] for m in available_models])
meta_y_rev = train_clean['Revenue'].values
meta_y_cogs = train_clean['COGS'].values

# Filter valid rows (where at least one model produced prediction)
valid_mask = meta_X_rev.any(axis=1)
meta_X_rev = meta_X_rev[valid_mask]
meta_X_cogs = meta_X_cogs[valid_mask]
meta_y_rev = meta_y_rev[valid_mask]
meta_y_cogs = meta_y_cogs[valid_mask]

# Train meta-learners (Ridge with standardization)
scaler_rev = StandardScaler()
scaler_cogs = StandardScaler()
meta_X_rev_scaled = scaler_rev.fit_transform(meta_X_rev)
meta_X_cogs_scaled = scaler_cogs.fit_transform(meta_X_cogs)

meta_rev = Ridge(alpha=1.0)
meta_cogs = Ridge(alpha=1.0)
meta_rev.fit(meta_X_rev_scaled, meta_y_rev)
meta_cogs.fit(meta_X_cogs_scaled, meta_y_cogs)

print(f'[STACK] Meta-learner coefficients (Rev):  { {m: round(w,3) for m,w in zip(available_models, meta_rev.coef_)} }')
print(f'[STACK] Meta-learner coefficients (COGS): { {m: round(w,3) for m,w in zip(available_models, meta_cogs.coef_)} }')

# OOF score of stacking
oof_stack_rev = meta_rev.predict(meta_X_rev_scaled)
oof_stack_cogs = meta_cogs.predict(meta_X_cogs_scaled)
print(f'[STACK] Stacking OOF MAE (Rev):  {mean_absolute_error(meta_y_rev, oof_stack_rev):,.0f}')
print(f'[STACK] Stacking OOF MAE (COGS): {mean_absolute_error(meta_y_cogs, oof_stack_cogs):,.0f}')

print('[STACK] Stacking ensemble ready!')

# ===== Cell 14 =====
# Feature importance
print('\n[IMPORTANCE] Top feature importances (LightGBM):')

if 'lgb' in models_rev and hasattr(models_rev['lgb'], 'feature_importances_'):
    importance = pd.DataFrame({
        'feature': selected_rev,
        'importance': models_rev['lgb'].feature_importances_
    }).sort_values('importance', ascending=False)

    print('\nRevenue - Top 15:')
    print(importance.head(15).to_string(index=False))
    importance.to_csv('feature_importance_revenue.csv', index=False)
    print('[IMPORTANCE] Saved to feature_importance_revenue.csv')

# ===== Cell 15 =====
# SHAP analysis
try:
    import shap
    SHAP_AVAILABLE = True
except ImportError:
    SHAP_AVAILABLE = False

if SHAP_AVAILABLE and 'lgb' in models_rev:
    print('\n[SHAP] Computing SHAP values (this may take a moment)...')
    shap_sample = X_final.sample(min(500, len(X_final)), random_state=RANDOM_SEED)
    explainer = shap.TreeExplainer(models_rev['lgb'])
    shap_values = explainer.shap_values(shap_sample)

    plt.figure(figsize=(12, 8))
    shap.summary_plot(shap_values, shap_sample, plot_type='bar', max_display=20, show=False)
    plt.title('SHAP Feature Importance - Revenue', fontsize=14, fontweight='bold')
    plt.tight_layout()
    plt.savefig('shap_importance.png', dpi=150, bbox_inches='tight')
    print('[SHAP] Saved shap_importance.png')

    shap_df = pd.DataFrame(shap_values, columns=selected_rev)
    shap_df.to_csv('shap_values.csv', index=False)
    print('[SHAP] Saved shap_values.csv')
else:
    print('[SHAP] SHAP not available or no LightGBM model')

# ===== Cell 15b: Seasonal Naive Baseline (TIP-007) =====
print('[BASELINE] Computing seasonal naive baseline...')

# Compute median by month + day_of_week from training data
seasonal_baseline = train_clean.groupby(['month', 'day_of_week']).agg(
    rev_baseline=('Revenue', 'median'),
    cogs_baseline=('COGS', 'median')
).reset_index()

# Yearly growth rate (CAGR)
first_year = train_clean['year'].min()
last_year = train_clean['year'].max()
first_avg = train_clean[train_clean['year'] == first_year]['Revenue'].mean()
last_avg = train_clean[train_clean['year'] == last_year]['Revenue'].mean()
n_years = last_year - first_year
if n_years > 0 and first_avg > 0:
    annual_growth = (last_avg / first_avg) ** (1/n_years) - 1
else:
    annual_growth = 0.03
print(f'[BASELINE] Annual growth rate: {annual_growth:.2%}')

# ===== Cell 16 =====
# Prepare test set
print('\n[TEST] Preparing test features...')

# Add time features already done
test_enhanced = test.copy()

# Merge seasonal baseline
test_enhanced = test_enhanced.merge(
    seasonal_baseline,
    on=['month', 'day_of_week'],
    how='left'
)

# Apply growth factor
years_ahead = test_enhanced['year'] - train_clean['year'].max()
growth_factor = (1 + annual_growth) ** years_ahead
test_enhanced['rev_baseline'] = test_enhanced['rev_baseline'] * growth_factor
test_enhanced['cogs_baseline'] = test_enhanced['cogs_baseline'] * growth_factor

# Fill missing baseline (some month×dow combos may not exist in train)
test_enhanced['rev_baseline'] = test_enhanced['rev_baseline'].fillna(train_clean['Revenue'].median())
test_enhanced['cogs_baseline'] = test_enhanced['cogs_baseline'].fillna(train_clean['COGS'].median())

print(f'[BASELINE] Baseline range - Rev: {test_enhanced["rev_baseline"].min():,.0f} to {test_enhanced["rev_baseline"].max():,.0f}')

# ===== TIP-001: Recursive prediction with history buffer =====
BUFFER_SIZE = 400

# Initialize history buffer from training data
history_rev = list(train_clean['Revenue'].values[-BUFFER_SIZE:])
history_cogs = list(train_clean['COGS'].values[-BUFFER_SIZE:])

print(f'[TEST] History buffer initialized with {len(history_rev)} days')

# Helper functions
def get_lag(history, lag):
    """Lấy giá trị lag từ buffer. Return median nếu không đủ dữ liệu."""
    if len(history) >= lag:
        return history[-lag]
    return np.median(history) if history else 0

def get_rolling(history, window, stat='mean'):
    """Tính rolling stat từ buffer."""
    data = history[-window:] if len(history) >= window else history
    if not data:
        return 0
    if stat == 'mean':   return np.mean(data)
    if stat == 'std':    return np.std(data) if len(data) > 1 else 0
    if stat == 'min':    return np.min(data)
    if stat == 'max':    return np.max(data)
    if stat == 'median': return np.median(data)

# Collect predictions
pred_rev_list = []
pred_cogs_list = []

print('[TEST] Starting recursive prediction loop...')
# Initialize horizon_day for blending
horizon_day = 1

for i, row in test_enhanced.iterrows():
    # Initialize horizon_day on first iteration
    if i == 0:
        horizon_day = 1

    feat = {}
    
    # Time features (đã có sẵn trong test_enhanced) + Fourier + Holidays
    time_feats = [
        'year','month','day','day_of_week','day_of_year','quarter',
        'week_of_year','is_weekend','is_month_start','is_month_end',
        'sin_day','cos_day','sin_month','cos_month','sin_dow','cos_dow',
        'rev_seasonal_index','cogs_seasonal_index',
        'active_promos','sessions','unique_visitors','page_views',
        'bounce_rate','avg_session_duration_sec'
    ]

    # Add Fourier features (multi-harmonic)
    fourier_patterns = ['sin_year_h', 'cos_year_h', 'sin_week_h', 'cos_week_h',
                        'sin_month_h', 'cos_month_h', 'sin_quarter', 'cos_quarter']
    fourier_feats = [c for c in test_enhanced.columns if any(pat in c for pat in fourier_patterns)]
    time_feats.extend(fourier_feats)

    # Add holiday features
    holiday_feats = ['days_to_tet', 'days_after_tet', 'days_to_fixed_holiday',
                     'is_tet_pre_week', 'is_tet_post_week', 'is_tet_season',
                     'is_near_holiday', 'is_holiday_week', 'tet_proximity_score']
    time_feats.extend([h for h in holiday_feats if h in test_enhanced.columns])

    for tc in time_feats:
        feat[tc] = row.get(tc, 0)

    # Month-end features — tính động từ date của từng ngày test
    date_i = pd.Timestamp(row['Date']) if 'Date' in row.index else pd.Timestamp(row.name)
    day_i = date_i.day
    days_in_month_i = date_i.days_in_month
    days_to_end_i = days_in_month_i - day_i

    feat['days_to_month_end']       = days_to_end_i
    feat['is_month_end_zone']       = int(days_to_end_i <= 3)
    feat['is_pre_month_end']        = int(days_to_end_i <= 6)
    feat['month_end_progress']      = float(np.clip(1 - days_to_end_i / 10, 0, 1))
    feat['month_end_spike_score']   = float(1 + 0.94 * np.exp(-0.3 * min(days_to_end_i, 15)))
    feat['month_end_x_peak_month']  = int(days_to_end_i <= 3 and date_i.month in [8, 12, 3, 1])

    # Biennial features
    feat['is_odd_year']           = int(date_i.year % 2)
    feat['expected_cogs_ratio']   = 0.903 if date_i.year % 2 == 1 else 0.848
    feat['is_test_period']        = int(date_i.year >= 2023)

    # Auxiliary features (TIP-002)
    aux_candidates = [
        'daily_items_sold', 'avg_item_price', 'unique_products',
        'new_customers', 'daily_returns', 'return_rate',
        'avg_rating', 'review_volume',
        'daily_payment_amount',
        'avg_delivery_days', 'daily_shipments',
    ]
    # Include category quantity columns if they exist
    aux_candidates.extend([c for c in test_enhanced.columns if c.startswith('cat_') and c.endswith('_qty')])

    for aux_col in aux_candidates:
        if aux_col in test_enhanced.columns:
            feat[aux_col] = row.get(aux_col, 0)

    # Lag features từ buffer
    for lag in [1,7,14,30,60,90,180,365]:
        feat[f'Revenue_lag_{lag}']  = get_lag(history_rev, lag)
        feat[f'COGS_lag_{lag}']     = get_lag(history_cogs, lag)

    # Rolling features từ buffer
    for w in [7,14,30,60,90]:
        for stat in ['mean','std','min','max','median']:
            feat[f'Revenue_rolling_{stat}_{w}'] = get_rolling(history_rev, w, stat)
            feat[f'COGS_rolling_{stat}_{w}']    = get_rolling(history_cogs, w, stat)

    # Interaction features
    rev_cogs_ratio = history_rev[-1] / (history_cogs[-1] + 1) if history_cogs else 1
    feat['rev_cogs_ratio_lag_7']  = get_lag(history_rev, 7) / (get_lag(history_cogs, 7) + 1)
    feat['rev_cogs_ratio_lag_30'] = get_lag(history_rev, 30) / (get_lag(history_cogs, 30) + 1)

    rm30 = get_rolling(history_rev, 30, 'mean')
    rs30 = get_rolling(history_rev, 30, 'std')
    cm30 = get_rolling(history_cogs, 30, 'mean')
    cs30 = get_rolling(history_cogs, 30, 'std')
    feat['Revenue_rolling_cv_30'] = rs30 / (rm30 + 1)
    feat['COGS_rolling_cv_30']    = cs30 / (cm30 + 1)

    lag7_rev  = get_lag(history_rev, 7)
    lag7_cogs = get_lag(history_cogs, 7)
    feat['Revenue_momentum_7'] = history_rev[-1] / (lag7_rev + 1)
    feat['COGS_momentum_7']    = history_cogs[-1] / (lag7_cogs + 1)

    # Predict
    feat_df = pd.DataFrame([feat])
    feat_df = feat_df.reindex(columns=selected_rev, fill_value=0)

    # Stacking prediction
    base_preds_rev = []
    base_preds_cogs = []
    for m in available_models:
        if m in models_rev:
            # Models trained on log-transformed targets, so predictions are in log space
            pred_log = models_rev[m].predict(feat_df)[0]
            base_preds_rev.append(inverse_transform(pred_log))
            pred_cogs_log = models_cogs[m].predict(feat_df)[0]
            base_preds_cogs.append(inverse_transform(pred_cogs_log))

    if base_preds_rev:
        bp_rev = np.array(base_preds_rev).reshape(1, -1)
        bp_cogs = np.array(base_preds_cogs).reshape(1, -1)
        p_rev = meta_rev.predict(scaler_rev.transform(bp_rev))[0]
        # For COGS: either use ratio model or stacking
        if USE_RATIO_COGS and 'model_ratio_final' in locals():
            # Build ratio features
            feat_ratio = feat_df.copy()
            feat_ratio['predicted_revenue'] = p_rev
            # Ensure column order includes 'predicted_revenue'
            if 'predicted_revenue' not in feat_ratio.columns:
                feat_ratio = feat_ratio.reindex(columns=list(feat_ratio.columns) + ['predicted_revenue'], fill_value=0)
            pred_ratio = model_ratio_final.predict(feat_ratio)[0]
            if USE_LOG_TRANSFORM:
                pred_ratio = np.exp(pred_ratio)
            pred_ratio = np.clip(pred_ratio, 0.5, 0.99)
            p_cogs = pred_ratio * p_rev
        else:
            bp_cogs = np.array(base_preds_cogs).reshape(1, -1)
            p_cogs = meta_cogs.predict(scaler_cogs.transform(bp_cogs))[0]
    else:
        p_rev, p_cogs = 0, 0

    # Horizon-aware blending with seasonal baseline (TIP-007)
    if len(history_rev) == 0:  # first iteration
        horizon_day = 1
    else:
        horizon_day = len(history_rev) + 1  # +1 because next prediction is horizon_day+1

    n_test_days = len(test_enhanced)
    alpha = min(0.35, (horizon_day / n_test_days) * 0.50)

    # Get baseline values
    baseline_rev = row.get('rev_baseline', p_rev)
    baseline_cogs = row.get('cogs_baseline', p_cogs)

    # Blend predictions
    p_rev = (1 - alpha) * p_rev + alpha * baseline_rev
    p_cogs = (1 - alpha) * p_cogs + alpha * baseline_cogs

    # Post-process immediately
    p_rev  = max(0, p_rev)
    p_cogs = max(0, min(p_cogs, p_rev * 0.95))

    pred_rev_list.append(p_rev)
    pred_cogs_list.append(p_cogs)

    # Cập nhật buffer cho ngày tiếp theo
    history_rev.append(p_rev)
    history_cogs.append(p_cogs)

    # Increment horizon_day for next iteration
    horizon_day += 1

# Final outlier clamp

pred_rev_ensemble  = np.array(pred_rev_list)
pred_cogs_ensemble = np.array(pred_cogs_list)

# Final outlier clamp
rev_upper = np.percentile(train_clean['Revenue'], 99.9)
cogs_upper = np.percentile(train_clean['COGS'], 99.9)
pred_rev_ensemble = np.clip(pred_rev_ensemble, 0, rev_upper * 1.2)
pred_cogs_ensemble = np.clip(pred_cogs_ensemble, 0, cogs_upper * 1.2)

print('[TEST] Recursive prediction complete!')

# ===== Cell 18 =====
# Create submission
submission = pd.DataFrame({
    'Date': test['Date'].dt.strftime('%Y-%m-%d'),
    'Revenue': np.round(pred_rev_ensemble, 2),
    'COGS': np.round(pred_cogs_ensemble, 2)
})

# Verify format
sample = pd.read_csv(SAMPLE_SUB)
assert len(submission) == len(sample), f'Row count mismatch: {len(submission)} vs {len(sample)}'
assert list(submission.columns) == list(sample.columns), 'Column mismatch'

submission.to_csv(OUT_FILE, index=False)

print('\n[SUCCESS] Submission file created!')
print(f'  File: {OUT_FILE}')
print(f'  Rows: {len(submission)}')
print(f'  Date range: {submission["Date"].iloc[0]} to {submission["Date"].iloc[-1]}')

print('\n' + '='*60)
print('SUMMARY')
print('='*60)
print(f'Revenue - Mean: {submission["Revenue"].mean():,.2f}, Min: {submission["Revenue"].min():,.2f}, Max: {submission["Revenue"].max():,.2f}')
print(f'COGS - Mean: {submission["COGS"].mean():,.2f}, Min: {submission["COGS"].min():,.2f}, Max: {submission["COGS"].max():,.2f}')
print(f'Avg COGS/Revenue ratio: {(submission["COGS"]/submission["Revenue"]).mean():.2%}')
print('\nNext steps:')
print('1. Submit to Kaggle')
print('2. Check leaderboard')
print('3. Tune hyperparameters if needed (see commented Optuna code)')
print('4. Include SHAP analysis in technical report')
print('='*60)
