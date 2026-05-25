using Microsoft.AspNetCore.Mvc;
namespace LuminaBackend.Controllers;

[ApiController]
[Route("api/[controller]")]
public class HealthController : ControllerBase
{
    [HttpGet]
    public IActionResult Get() => Ok(new { Status = "Healthy", Timestamp = DateTime.UtcNow, Version = "1.0.0" });
}
