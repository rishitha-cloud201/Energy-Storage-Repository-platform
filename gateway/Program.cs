using System.Net.Http.Json;
using System.Text.Json;
var builder = WebApplication.CreateBuilder(args);
builder.Services.AddHttpClient("optimizer", client => {
    client.BaseAddress = new Uri(builder.Configuration["OptimizerUrl"] ?? "http://127.0.0.1:8000");
    client.Timeout = TimeSpan.FromSeconds(30);
});
var app = builder.Build();
app.MapGet("/health", () => Results.Ok(new { status = "ok" }));
app.MapPost("/api/dispatch", async (JsonElement input, IHttpClientFactory factory, CancellationToken ct) => {
    try {
        using var response = await factory.CreateClient("optimizer").PostAsJsonAsync("/api/dispatch", input, ct);
        return Results.Content(await response.Content.ReadAsStringAsync(ct), "application/json", statusCode: (int)response.StatusCode);
    } catch (HttpRequestException) {
        return Results.Problem("Optimizer unavailable", statusCode: 502);
    } catch (OperationCanceledException) when (!ct.IsCancellationRequested) {
        return Results.Problem("Optimizer timed out", statusCode: 504);
    }
});
app.Run();
