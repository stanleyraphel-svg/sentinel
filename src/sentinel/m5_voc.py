"""M5: what learners complain about, and which experiences drive NPS."""
import numpy as np
import pandas as pd
from sklearn.decomposition import NMF
from sklearn.feature_extraction.text import TfidfVectorizer

STOP = ["the", "is", "and", "a", "to", "for", "of", "in", "my", "with", "but", "no", "not", "till", "now",
        "after", "what", "which", "was", "very", "too", "still", "nahi", "hai", "ka", "ke", "ki", "kiya",
        "tha", "ab", "koi", "hi", "karta", "karti", "bahut", "pada", "kuch", "itna", "aa", "raha", "said"]


def topics(verbatims, k=16, seed=0):
    """Over-cluster on purpose (k=16 for ~6 real themes): rare themes only get a component when k is generous.
    You then name and merge components into themes; the model never names them for you."""
    vec = TfidfVectorizer(stop_words=STOP, min_df=3)
    X = vec.fit_transform(verbatims)
    nmf = NMF(n_components=k, init="nndsvda", random_state=seed, max_iter=800)
    W = nmf.fit_transform(X)
    words = np.array(vec.get_feature_names_out())
    top = {i: list(words[np.argsort(-nmf.components_[i])[:5]]) for i in range(k)}
    return W.argmax(axis=1), top


def components_for(top, keywords, n_words=3):
    """Merge step: components whose top words hit the theme's keywords."""
    return [i for i, w in top.items() if set(w[:n_words]) & set(keywords)]


def topic_lift(assign, flagged, topic_ids):
    a, f = pd.Series(assign).isin(topic_ids), pd.Series(flagged, dtype=bool).to_numpy()
    share_f, share_o = a[f].mean(), a[~f].mean()
    return share_f, share_o, share_f / share_o


def relative_weights(X, y):
    """Johnson's relative weights: each driver's share of explained variance, robust to correlated drivers."""
    X = (X - X.mean()) / X.std()
    y = (y - y.mean()) / y.std()
    R = np.corrcoef(X.T)
    vals, vecs = np.linalg.eigh(R)
    Lam = vecs @ np.diag(np.sqrt(vals)) @ vecs.T                       # correlation of X with its orthogonal twin Z
    beta = np.linalg.solve(Lam, X.T @ y / (len(y) - 1))              # regress y on Z
    raw = (Lam ** 2) @ (beta ** 2)
    return pd.Series(raw / raw.sum(), index=X.columns).sort_values(ascending=False)
