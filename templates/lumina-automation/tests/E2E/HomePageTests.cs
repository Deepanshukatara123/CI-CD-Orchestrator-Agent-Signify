using FluentAssertions;
using LuminaAutomation.Fixtures;
using Microsoft.Playwright;
using Xunit;

namespace LuminaAutomation.E2E;

[Trait("Category", "E2E")]
public class HomePageTests : IClassFixture<PlaywrightFixture>
{
    private readonly IBrowser _browser;
    public HomePageTests(PlaywrightFixture fixture) { _browser = fixture.Browser; }

    [Fact]
    public async Task HomePage_ShouldDisplayWelcomeMessage()
    {
        var page = await _browser.NewPageAsync();
        await page.GotoAsync(TestSettings.BaseUrl);
        var heading = await page.TextContentAsync("h2");
        heading.Should().Contain("Welcome to LuminaShop");
    }
}
