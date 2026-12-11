# Polyglot integration lab

Run the Python optimizer with `python -m uvicorn energy_storage.api:app --port 8000`. With .NET 8 SDK installed, run `dotnet run --project gateway/EnergyGateway.csproj --urls http://localhost:5080`. POST the same dispatch JSON to port 5080. The C# gateway forwards the request and preserves upstream HTTP status; connection failures and timeouts map to 502 and 504. This is a local demonstration, not an authenticated production gateway.

Generate synthetic scenario results with `python -m energy_storage.export scenario_results.csv`. Run models/scenario_summary.sas in a SAS environment with the repository root as working directory. The SAS program reads actual solver-generated synthetic results. Run `gams models/dispatch.gms` in a licensed or compatible demo environment; the reference case asserts $450. SAS and GAMS runtime verification is pending. No live market data or forecasts are implied.
