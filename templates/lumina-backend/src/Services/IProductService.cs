using LuminaBackend.Models;
namespace LuminaBackend.Services;
public interface IProductService
{
    IEnumerable<Product> GetAllProducts();
    Product? GetProductById(int id);
}
