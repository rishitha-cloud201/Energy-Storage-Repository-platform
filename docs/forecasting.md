# Forecasting experiment

The ridge autoregression baseline uses lagged hourly prices, chronological train/test separation and training-only scaling. The held-out one-step predictions use observed previous hours, not future observations. MAE and RMSE are compared with persistence. This is not a day-ahead trading forecast.

Run `python -m pytest tests/test_forecast.py`. To use an external hourly price series, load a chronologically ordered, finite USD/MWh column and call `energy_storage.forecast.backtest(prices)`. Validate timestamps, missing intervals, market and units before use. The included test uses synthetic periodic data; real market data validation remains outstanding.
