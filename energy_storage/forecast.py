"""Chronological one-step backtest with a regularized autoregressive model."""
import numpy as np

def backtest(prices, lag=24, train_fraction=.7, alpha=1.0):
    p = np.asarray(prices, dtype=float)
    if p.ndim != 1 or not np.isfinite(p).all() or not 1 <= lag or len(p) < 4*lag or not .5 <= train_fraction <= .9 or not np.isfinite(alpha) or alpha <= 0:
        raise ValueError("Invalid series or backtest configuration")
    split = int(len(p)*train_fraction)
    x = np.array([p[i-lag:i] for i in range(lag,len(p))])
    y = p[lag:]
    n = split-lag
    train = x[:n]
    mean = train.mean(axis=0)
    scale = train.std(axis=0)
    scale[scale == 0] = 1
    z = (train-mean)/scale
    center = y[:n].mean()
    weights = np.linalg.solve(z.T@z+alpha*np.eye(lag), z.T@(y[:n]-center))
    predicted = (x[n:]-mean)/scale@weights+center
    actual = y[n:]
    baseline = x[n:,-1]
    def metrics(pred):
        return {"mae":float(np.mean(np.abs(actual-pred))),"rmse":float(np.sqrt(np.mean((actual-pred)**2)))}
    return {"train_end":split,"test_count":len(actual),"ridge":metrics(predicted),"persistence":metrics(baseline)}
