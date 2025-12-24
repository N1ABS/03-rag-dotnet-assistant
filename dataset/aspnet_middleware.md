# ASP.NET Core Middleware

## Overview

Middleware in ASP.NET Core is software that's assembled into an application pipeline to handle requests and responses. Each component in the middleware pipeline can choose to pass the request to the next component or short-circuit the pipeline.

## Middleware Pipeline

The middleware pipeline is built using the `IApplicationBuilder` in the `Startup.Configure` method (or `Program.cs` in .NET 6+):

```csharp
var builder = WebApplication.CreateBuilder(args);
var app = builder.Build();

app.UseHttpsRedirection();
app.UseStaticFiles();
app.UseRouting();
app.UseAuthentication();
app.UseAuthorization();
app.MapControllers();

app.Run();
```

## How Middleware Works

Each middleware component:
1. Receives the request
2. Can perform operations before calling the next middleware
3. Calls the next middleware in the pipeline
4. Can perform operations after the next middleware returns
5. Returns the response

```csharp
app.Use(async (context, next) =>
{
    // Before next middleware
    Console.WriteLine("Before");
    
    await next(context); // Call next middleware
    
    // After next middleware
    Console.WriteLine("After");
});
```

## Built-in Middleware

### Common Middleware Components

1. **UseExceptionHandler**: Global exception handling
2. **UseHttpsRedirection**: Redirects HTTP requests to HTTPS
3. **UseStaticFiles**: Serves static files (CSS, JS, images)
4. **UseRouting**: Adds route matching to the pipeline
5. **UseCors**: Enables Cross-Origin Resource Sharing
6. **UseAuthentication**: Adds authentication capabilities
7. **UseAuthorization**: Adds authorization capabilities
8. **UseSession**: Enables session state
9. **UseResponseCaching**: Adds response caching
10. **UseResponseCompression**: Compresses responses

## Order Matters

Middleware order is critical. Common order:

```csharp
app.UseExceptionHandler("/Error");
app.UseHsts();
app.UseHttpsRedirection();
app.UseStaticFiles();
app.UseRouting();
app.UseCors();
app.UseAuthentication();
app.UseAuthorization();
app.UseSession();
app.UseResponseCaching();
app.MapControllers();
app.MapRazorPages();
```

## Custom Middleware

### Inline Middleware

```csharp
app.Use(async (context, next) =>
{
    var userAgent = context.Request.Headers["User-Agent"].ToString();
    Console.WriteLine($"User-Agent: {userAgent}");
    
    await next(context);
});
```

### Class-Based Middleware

```csharp
public class RequestTimingMiddleware
{
    private readonly RequestDelegate _next;
    private readonly ILogger<RequestTimingMiddleware> _logger;

    public RequestTimingMiddleware(RequestDelegate next, ILogger<RequestTimingMiddleware> logger)
    {
        _next = next;
        _logger = logger;
    }

    public async Task InvokeAsync(HttpContext context)
    {
        var stopwatch = Stopwatch.StartNew();
        
        await _next(context);
        
        stopwatch.Stop();
        _logger.LogInformation(
            "Request {Method} {Path} took {ElapsedMilliseconds}ms",
            context.Request.Method,
            context.Request.Path,
            stopwatch.ElapsedMilliseconds);
    }
}

// Extension method for convenience
public static class RequestTimingMiddlewareExtensions
{
    public static IApplicationBuilder UseRequestTiming(this IApplicationBuilder builder)
    {
        return builder.UseMiddleware<RequestTimingMiddleware>();
    }
}

// Usage
app.UseRequestTiming();
```

## Middleware with Dependencies

Middleware can use dependency injection:

```csharp
public class ApiKeyMiddleware
{
    private readonly RequestDelegate _next;

    public ApiKeyMiddleware(RequestDelegate next)
    {
        _next = next;
    }

    public async Task InvokeAsync(HttpContext context, IApiKeyValidator validator)
    {
        var apiKey = context.Request.Headers["X-API-Key"].FirstOrDefault();
        
        if (string.IsNullOrEmpty(apiKey))
        {
            context.Response.StatusCode = 401;
            await context.Response.WriteAsync("API Key is missing");
            return;
        }

        if (!await validator.ValidateAsync(apiKey))
        {
            context.Response.StatusCode = 403;
            await context.Response.WriteAsync("Invalid API Key");
            return;
        }

        await _next(context);
    }
}
```

## Terminal Middleware

Terminal middleware doesn't call the next middleware:

```csharp
app.Run(async context =>
{
    await context.Response.WriteAsync("Hello from terminal middleware!");
});
```

## Conditional Middleware

Execute middleware based on conditions:

```csharp
// MapWhen
app.MapWhen(
    context => context.Request.Path.StartsWithSegments("/api"),
    appBuilder =>
    {
        appBuilder.UseMiddleware<ApiLoggingMiddleware>();
    });

// UseWhen
app.UseWhen(
    context => context.Request.Path.StartsWithSegments("/admin"),
    appBuilder =>
    {
        appBuilder.UseMiddleware<AdminAuthMiddleware>();
    });
```

## Request and Response Manipulation

### Reading Request Body

```csharp
app.Use(async (context, next) =>
{
    context.Request.EnableBuffering(); // Allow multiple reads
    
    using var reader = new StreamReader(context.Request.Body, leaveOpen: true);
    var body = await reader.ReadToEndAsync();
    context.Request.Body.Position = 0; // Reset position
    
    // Process body...
    
    await next(context);
});
```

### Modifying Response

```csharp
app.Use(async (context, next) =>
{
    var originalBodyStream = context.Response.Body;
    
    using var responseBody = new MemoryStream();
    context.Response.Body = responseBody;
    
    await next(context);
    
    // Read response
    context.Response.Body.Seek(0, SeekOrigin.Begin);
    var text = await new StreamReader(context.Response.Body).ReadToEndAsync();
    context.Response.Body.Seek(0, SeekOrigin.Begin);
    
    // Modify and write back
    await responseBody.CopyToAsync(originalBodyStream);
});
```

## Error Handling Middleware

```csharp
public class ErrorHandlingMiddleware
{
    private readonly RequestDelegate _next;
    private readonly ILogger<ErrorHandlingMiddleware> _logger;

    public ErrorHandlingMiddleware(RequestDelegate next, ILogger<ErrorHandlingMiddleware> logger)
    {
        _next = next;
        _logger = logger;
    }

    public async Task InvokeAsync(HttpContext context)
    {
        try
        {
            await _next(context);
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "An unhandled exception occurred");
            await HandleExceptionAsync(context, ex);
        }
    }

    private static Task HandleExceptionAsync(HttpContext context, Exception exception)
    {
        var code = HttpStatusCode.InternalServerError;
        
        if (exception is NotFoundException) code = HttpStatusCode.NotFound;
        else if (exception is UnauthorizedException) code = HttpStatusCode.Unauthorized;
        else if (exception is ValidationException) code = HttpStatusCode.BadRequest;

        var result = JsonSerializer.Serialize(new { error = exception.Message });
        context.Response.ContentType = "application/json";
        context.Response.StatusCode = (int)code;
        
        return context.Response.WriteAsync(result);
    }
}
```

## Best Practices

1. **Order middleware correctly**: Critical for proper request processing
2. **Keep middleware focused**: Each middleware should have a single responsibility
3. **Use async/await**: All middleware should be asynchronous
4. **Handle exceptions properly**: Use exception handling middleware early in the pipeline
5. **Be careful with short-circuiting**: Only skip remaining middleware when necessary
6. **Dispose resources properly**: Use `using` statements for disposable resources
7. **Test middleware independently**: Unit test middleware logic
8. **Use built-in middleware when possible**: Don't reinvent the wheel
9. **Document custom middleware**: Explain what it does and where it should be placed
10. **Consider performance**: Middleware runs for every request

## Performance Considerations

- Minimize work in middleware since it runs for every request
- Use caching when appropriate
- Avoid blocking operations
- Use response buffering carefully (memory implications)
- Consider conditional middleware for specific routes

Middleware is a powerful feature in ASP.NET Core that enables modular request processing and provides flexibility in building web applications.
