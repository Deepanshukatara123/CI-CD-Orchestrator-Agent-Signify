namespace LuminaAutomation.Fixtures;

public static class TestSettings
{
    public static string BaseUrl => Environment.GetEnvironmentVariable("BASE_URL") ?? "http://localhost:4200";
    public static string ApiUrl => Environment.GetEnvironmentVariable("API_URL") ?? "http://localhost:5000";
}
