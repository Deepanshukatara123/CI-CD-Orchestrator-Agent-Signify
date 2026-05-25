using FluentAssertions;
using LuminaAutomation.Fixtures;
using RestSharp;
using System.Net;
using Xunit;

namespace LuminaAutomation.Api;

[Trait("Category", "Api")]
public class ProductApiTests
{
    private readonly RestClient _client = new(TestSettings.ApiUrl);

    [Fact]
    public async Task GetProducts_ShouldReturnOk()
    {
        var response = await _client.ExecuteAsync(new RestRequest("/api/products"));
        response.StatusCode.Should().Be(HttpStatusCode.OK);
    }

    [Fact]
    public async Task HealthEndpoint_ShouldReturnHealthy()
    {
        var response = await _client.ExecuteAsync(new RestRequest("/health"));
        response.StatusCode.Should().Be(HttpStatusCode.OK);
        response.Content.Should().Contain("Healthy");
    }
}
