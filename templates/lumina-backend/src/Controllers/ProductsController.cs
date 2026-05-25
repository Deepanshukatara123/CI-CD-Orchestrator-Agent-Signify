using Microsoft.AspNetCore.Mvc;
using LuminaBackend.Models;
using LuminaBackend.Services;

namespace LuminaBackend.Controllers;

[ApiController]
[Route("api/[controller]")]
public class ProductsController : ControllerBase
{
    private readonly IProductService _svc;
    public ProductsController(IProductService svc) { _svc = svc; }

    [HttpGet]
    public ActionResult<ApiResponse<IEnumerable<Product>>> GetAll()
        => Ok(ApiResponse<IEnumerable<Product>>.Ok(_svc.GetAllProducts()));

    [HttpGet("{id:int}")]
    public ActionResult<ApiResponse<Product>> GetById(int id)
    {
        var p = _svc.GetProductById(id);
        return p is null
            ? NotFound(ApiResponse<Product>.Fail($"Product {id} not found"))
            : Ok(ApiResponse<Product>.Ok(p));
    }
}
