# Historical market data workflow

Obtain hourly historical locational marginal prices from a public market operator, such as [PJM Data Miner](https://dataminer2.pjm.com/). Select one market, one pricing node, one price definition and a continuous hourly interval. Preserve source URL, node, market, download date and units alongside the file. Follow the provider's access and redistribution terms.

Normalize to CSV columns timestamp (ISO 8601 with UTC offset) and price_usd_mwh (USD/MWh). Do not mix day-ahead and real-time prices. Convert local timestamps to UTC before sorting; resolve daylight-saving ambiguity using the source's offset. Do not silently fill missing hours.

Run `python -m energy_storage.historical prices.csv` with at least 96 consecutive hours. The loader rejects gaps, duplicates, naive timestamps and nonfinite prices. The report includes chronological one-step forecast MAE/RMSE versus persistence and a last-day perfect-foresight dispatch benchmark. The latter is an upper-bound illustration, not a realized trading strategy.

The automated test uses generated fixture data. No actual market dataset has been downloaded or validated yet. Do not describe the fixture as historical market observations.
