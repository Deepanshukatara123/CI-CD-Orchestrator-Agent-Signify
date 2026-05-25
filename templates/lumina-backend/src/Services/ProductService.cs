using LuminaBackend.Models;
using LuminaBackend.Repositories;

namespace LuminaBackend.Services;

public class ProductService : IProductService
{
    private readonly IProductRepository _repository;
    public ProductService(IProductRepository repository) { _repository = repository; }
    public IEnumerable<Product> GetAllProducts() => _repository.GetAll();
    public Product? GetProductById(int id) => _repository.GetById(id);
}
