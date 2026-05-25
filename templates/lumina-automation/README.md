# lumina-automation — Test Suite

Automated E2E and API tests for LuminaShop.

## Tech Stack

- xUnit test framework
- Playwright for browser-based E2E testing
- RestSharp for API integration testing
- FluentAssertions for readable assertions

## Running Tests

```bash
dotnet restore
dotnet build
pwsh bin/Debug/net9.0/playwright.ps1 install
dotnet test
```

## Filter by category

```bash
dotnet test --filter "Category=Api"
dotnet test --filter "Category=E2E"
```
