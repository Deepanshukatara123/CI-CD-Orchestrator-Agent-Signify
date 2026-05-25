using System.Globalization;
using CsvHelper;
using CsvHelper.Configuration;
using LuminaBackend.Models;

namespace LuminaBackend.Repositories;

public class CsvProductRepository : IProductRepository
{
    private readonly List<Product> _products;

    public CsvProductRepository(IWebHostEnvironment env)
    {
        var filePath = Path.Combine(env.ContentRootPath, "Data", "products.csv");
        _products = LoadProducts(filePath);
    }

    public IEnumerable<Product> GetAll() => _products;
    public Product? GetById(int id) => _products.FirstOrDefault(p => p.Id == id);

    private static List<Product> LoadProducts(string path)
    {
        if (!File.Exists(path))
            return GetSeedData();
        using var reader = new StreamReader(path);
        using var csv = new CsvReader(reader, new CsvConfiguration(CultureInfo.InvariantCulture)
        { HeaderValidated = null, MissingFieldFound = null });
        return csv.GetRecords<Product>().ToList();
    }

    private static List<Product> GetSeedData() =>
    [
        new() { Id = 1, Name = "Wireless Headphones", Description = "Premium noise-cancelling headphones", Price = 199.99m, Category = "Electronics" },
        new() { Id = 2, Name = "Leather Backpack", Description = "Handcrafted genuine leather backpack", Price = 149.50m, Category = "Accessories" },
        new() { Id = 3, Name = "Smart Watch", Description = "Fitness tracker with heart rate monitor", Price = 299.00m, Category = "Electronics" },
    ];
}
