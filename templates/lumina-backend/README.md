# lumina-backend — .NET 9 ASP.NET Core API

LuminaShop backend API with Excel/CSV data repositories.

## Tech Stack

- .NET 9 + ASP.NET Core Web API
- CsvHelper for CSV data access
- EPPlus for Excel data access
- Swagger/OpenAPI documentation

## Getting Started

```bash
dotnet restore
dotnet run
# API runs at http://localhost:5000
# Swagger UI at http://localhost:5000/swagger
```

## Endpoints

| Method | Route | Description |
|--------|-------|-------------|
| GET | `/health` | Health check |
| GET | `/api/products` | List all products |
| GET | `/api/products/{id}` | Get product by ID |

## Folder Structure

```
src/
├── Controllers/    # API endpoints
├── Services/       # Business logic
├── Repositories/   # Data access (CSV/Excel)
└── Models/         # Domain & DTO models
```
