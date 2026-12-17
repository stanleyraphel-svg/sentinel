"""M6: weekly collections for the next 13 weeks, with honest backtesting."""
import numpy as np
import pandas as pd

H = 13          # forecast horizon, weeks
SEASON = 4      # seasonal-naive period: ~one month of weeks


def weekly_collections(pay, end="2026-06-29"):
    clean = pay[~pay["is_duplicate_capture"] & ~pay["is_orphan"]]
    w = clean.set_index("paid_ts")["amount_inr"].resample("W-SUN").sum() / 1e5      # ₹ lakh per week
    return w[(w.index >= "2024-01-07") & (w.index <= end)]


def month_end_share(pay):
    p = pay[~pay["is_duplicate_capture"] & ~pay["is_orphan"]]
    last5 = p["paid_ts"].dt.day > p["paid_ts"].dt.days_in_month - 5
    return p.loc[last5, "amount_inr"].sum() / p["amount_inr"].sum()


def calendar_features(idx):
    days = pd.DataFrame({d: idx - pd.Timedelta(days=d) for d in range(7)})       # the 7 days of each week
    month_end = sum((days[d].dt.day > days[d].dt.days_in_month - 5).astype(int) for d in range(7))
    t = np.arange(len(idx)) / 52
    return pd.DataFrame({"const": 1.0, "t": t, "t2": t ** 2, "month_end_days": month_end.to_numpy(),
                         "festive": idx.month.isin([10, 11]).astype(int),
                         "post_price_rise": (idx >= "2026-01-01").astype(int)}, index=idx)


def ols(y, X):
    beta, *_ = np.linalg.lstsq(X.to_numpy(), y.to_numpy(), rcond=None)
    return beta


def fit_predict(y_train, X_train, X_future, q=(0.1, 0.9), inner=20, step=2):
    """OLS on calendar features, fitted on LOG collections: the series grows, so errors are proportional.
    The interval comes from the model's OWN past out-of-sample errors at the same horizon
    (in-sample residuals are far too optimistic for 13 weeks ahead)."""
    ly, h = np.log(y_train), len(X_future)
    errors = []
    for j in range(inner):
        o = len(ly) - h - j * step
        if o < 52:
            break
        b = ols(ly.iloc[:o], X_train.iloc[:o])
        errors.append(ly.iloc[o:o + h].to_numpy() - X_train.iloc[o:o + h].to_numpy() @ b)
    errors = np.concatenate(errors)
    point = X_future.to_numpy() @ ols(ly, X_train)
    return np.exp(point), np.exp(point + np.quantile(errors, q[0])), np.exp(point + np.quantile(errors, q[1]))


def seasonal_naive(y_train, h=H, m=SEASON):
    last = y_train.to_numpy()[-m:]
    return np.resize(last, h)


def backtest(y, folds=12, step=4, h=H):
    X = calendar_features(y.index)
    scale = np.mean(np.abs(y.to_numpy()[SEASON:] - y.to_numpy()[:-SEASON]))   # in-sample seasonal-naive MAE
    rows = []
    for j in range(folds):
        origin = len(y) - h - (folds - 1 - j) * step
        tr, te = slice(0, origin), slice(origin, origin + h)
        point, lo, hi = fit_predict(y.iloc[tr], X.iloc[tr], X.iloc[te])
        naive = seasonal_naive(y.iloc[tr], h)
        actual = y.iloc[te].to_numpy()
        rows.append({"origin": y.index[origin].date(),
                     "mase_model": np.mean(np.abs(actual - point)) / scale,
                     "mase_naive": np.mean(np.abs(actual - naive)) / scale,
                     "coverage_80": np.mean((actual >= lo) & (actual <= hi))})
    return pd.DataFrame(rows)


def forecast(y, h=H):
    """The next h weeks, from all history: the number that goes on the report."""
    future = pd.date_range(y.index[-1] + pd.Timedelta(weeks=1), periods=h, freq="W-SUN")
    X = calendar_features(y.index.append(future))
    point, lo, hi = fit_predict(y, X.iloc[:len(y)], X.iloc[len(y):])
    return pd.DataFrame({"week_ending": future, "forecast_lakh": point, "lo80_lakh": lo, "hi80_lakh": hi})
