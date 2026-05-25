using LuminaBackend.Models;

namespace LuminaBackend.Repositories;

public interface IProductRepository
{
    IEnumerable<Product> GetAll();
    Product? GetById(int id);
}
