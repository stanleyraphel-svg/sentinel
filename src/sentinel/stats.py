"""Small, dependency-free statistics helpers you can explain line by line."""
import numpy as np
from scipy import stats


def ols_cluster(y, X, clusters):
    """OLS with cluster-robust (CR1) standard errors. X must already include an intercept."""
    y, X = np.asarray(y, float), np.asarray(X, float)
    XtX_inv = np.linalg.pinv(X.T @ X)
    beta = XtX_inv @ X.T @ y
    u = y - X @ beta
    groups = np.unique(clusters)
    meat = np.zeros((X.shape[1], X.shape[1]))
    for g in groups:
        idx = clusters == g
        s = X[idx].T @ u[idx]
        meat += np.outer(s, s)
    G, n, k = len(groups), *X.shape
    V = (G / (G - 1)) * ((n - 1) / (n - k)) * XtX_inv @ meat @ XtX_inv
    se = np.sqrt(np.diag(V))
    t_crit = stats.t.ppf(0.975, G - 1)                 # few clusters -> t with G-1 df, not 1.96
    return beta, se, beta - t_crit * se, beta + t_crit * se
