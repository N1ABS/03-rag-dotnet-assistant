# .NET Configuration and Options Pattern

## Configuration in .NET

.NET provides a flexible configuration system that supports multiple configuration sources and formats.

## Configuration Sources

Configuration can be loaded from multiple sources:

1. **appsettings.json** - Default configuration file
2. **appsettings.{Environment}.json** - Environment-specific settings
3. **User Secrets** - Development secrets
4. **Environment Variables** - System and container configurations
5. **Command-line Arguments** - Runtime parameters
6. **Azure Key Vault** - Cloud-based secrets management
7. **Custom Providers** - Database, external services, etc.

### Configuration Hierarchy

Later sources override earlier ones:

```csharp
var builder = WebApplication.CreateBuilder(args);

// Default order (last wins):
// 1. appsettings.json
// 2. appsettings.{Environment}.json
// 3. User Secrets (Development only)
// 4. Environment Variables
// 5. Command-line arguments

builder.Configuration
    .AddJsonFile("appsettings.json", optional: false, reloadOnChange: true)
    .AddJsonFile($"appsettings.{builder.Environment.EnvironmentName}.json", optional: true)
    .AddEnvironmentVariables()
    .AddCommandLine(args);
```

## Configuration Structure

### appsettings.json Example

```json
{
  "Logging": {
    "LogLevel": {
      "Default": "Information",
      "Microsoft.AspNetCore": "Warning"
    }
  },
  "ConnectionStrings": {
    "DefaultConnection": "Server=localhost;Database=MyDb;Trusted_Connection=True;"
  },
  "AppSettings": {
    "ApplicationName": "MyApp",
    "Version": "1.0.0",
    "Features": {
      "EnableFeatureX": true,
      "MaxRetries": 3
    }
  },
  "EmailSettings": {
    "SmtpServer": "smtp.example.com",
    "Port": 587,
    "FromAddress": "noreply@example.com",
    "EnableSsl": true
  }
}
```

## Reading Configuration

### Direct Access

```csharp
public class MyService
{
    private readonly IConfiguration _configuration;

    public MyService(IConfiguration configuration)
    {
        _configuration = configuration;
    }

    public void DoSomething()
    {
        // Simple value
        var appName = _configuration["AppSettings:ApplicationName"];
        
        // Connection string
        var connectionString = _configuration.GetConnectionString("DefaultConnection");
        
        // Typed value
        var maxRetries = _configuration.GetValue<int>("AppSettings:Features:MaxRetries");
        
        // Section
        var emailSection = _configuration.GetSection("EmailSettings");
        var smtpServer = emailSection["SmtpServer"];
    }
}
```

## Options Pattern

The Options pattern provides strongly-typed access to configuration settings.

### Define Options Classes

```csharp
public class EmailSettings
{
    public const string SectionName = "EmailSettings";
    
    public string SmtpServer { get; set; } = string.Empty;
    public int Port { get; set; }
    public string FromAddress { get; set; } = string.Empty;
    public bool EnableSsl { get; set; }
    public string? Username { get; set; }
    public string? Password { get; set; }
}

public class AppSettings
{
    public const string SectionName = "AppSettings";
    
    public string ApplicationName { get; set; } = string.Empty;
    public string Version { get; set; } = string.Empty;
    public FeatureSettings Features { get; set; } = new();
}

public class FeatureSettings
{
    public bool EnableFeatureX { get; set; }
    public int MaxRetries { get; set; }
}
```

### Register Options

```csharp
// In Program.cs or Startup.cs
builder.Services.Configure<EmailSettings>(
    builder.Configuration.GetSection(EmailSettings.SectionName));

builder.Services.Configure<AppSettings>(
    builder.Configuration.GetSection(AppSettings.SectionName));
```

### Consume Options

There are three interfaces for accessing options:

#### IOptions<T>
Singleton, no reload support:

```csharp
public class EmailService
{
    private readonly EmailSettings _settings;

    public EmailService(IOptions<EmailSettings> options)
    {
        _settings = options.Value;
    }

    public async Task SendEmailAsync(string to, string subject, string body)
    {
        // Use _settings.SmtpServer, etc.
    }
}
```

#### IOptionsSnapshot<T>
Scoped, reloads per request:

```csharp
public class MyController : ControllerBase
{
    private readonly AppSettings _settings;

    public MyController(IOptionsSnapshot<AppSettings> options)
    {
        _settings = options.Value; // Refreshed per request
    }
}
```

#### IOptionsMonitor<T>
Singleton, real-time reload:

```csharp
public class BackgroundService
{
    private readonly IOptionsMonitor<AppSettings> _optionsMonitor;

    public BackgroundService(IOptionsMonitor<AppSettings> optionsMonitor)
    {
        _optionsMonitor = optionsMonitor;
        
        // Subscribe to changes
        _optionsMonitor.OnChange(settings =>
        {
            Console.WriteLine($"Configuration changed: {settings.ApplicationName}");
        });
    }

    public void DoWork()
    {
        var currentSettings = _optionsMonitor.CurrentValue;
        // Use currentSettings
    }
}
```

## Options Validation

### Data Annotations

```csharp
public class EmailSettings
{
    public const string SectionName = "EmailSettings";
    
    [Required]
    [EmailAddress]
    public string FromAddress { get; set; } = string.Empty;
    
    [Required]
    [Range(1, 65535)]
    public int Port { get; set; }
    
    [Url]
    public string SmtpServer { get; set; } = string.Empty;
}

// Register with validation
builder.Services.AddOptions<EmailSettings>()
    .Bind(builder.Configuration.GetSection(EmailSettings.SectionName))
    .ValidateDataAnnotations()
    .ValidateOnStart(); // Validates at startup
```

### Custom Validation

```csharp
builder.Services.AddOptions<EmailSettings>()
    .Bind(builder.Configuration.GetSection(EmailSettings.SectionName))
    .Validate(settings =>
    {
        if (settings.EnableSsl && settings.Port == 25)
        {
            return false; // SSL shouldn't use port 25
        }
        return true;
    }, "Invalid SSL/Port combination")
    .ValidateOnStart();
```

### IValidateOptions<T>

```csharp
public class EmailSettingsValidation : IValidateOptions<EmailSettings>
{
    public ValidateOptionsResult Validate(string name, EmailSettings options)
    {
        var errors = new List<string>();

        if (string.IsNullOrWhiteSpace(options.SmtpServer))
        {
            errors.Add("SMTP server is required");
        }

        if (options.Port <= 0 || options.Port > 65535)
        {
            errors.Add("Port must be between 1 and 65535");
        }

        if (options.EnableSsl && options.Port == 25)
        {
            errors.Add("SSL should not use port 25");
        }

        return errors.Count > 0 
            ? ValidateOptionsResult.Fail(errors)
            : ValidateOptionsResult.Success;
    }
}

// Register
builder.Services.AddSingleton<IValidateOptions<EmailSettings>, EmailSettingsValidation>();
```

## Named Options

Configure multiple instances of the same options class:

```csharp
builder.Services.Configure<EmailSettings>("Primary", 
    builder.Configuration.GetSection("EmailSettings:Primary"));
    
builder.Services.Configure<EmailSettings>("Secondary", 
    builder.Configuration.GetSection("EmailSettings:Secondary"));

// Usage
public class EmailService
{
    private readonly IOptionsMonitor<EmailSettings> _optionsMonitor;

    public EmailService(IOptionsMonitor<EmailSettings> optionsMonitor)
    {
        _optionsMonitor = optionsMonitor;
    }

    public void SendFromPrimary()
    {
        var primarySettings = _optionsMonitor.Get("Primary");
        // Use primary settings
    }

    public void SendFromSecondary()
    {
        var secondarySettings = _optionsMonitor.Get("Secondary");
        // Use secondary settings
    }
}
```

## Environment Variables

### Naming Convention

Environment variables use `__` (double underscore) as section delimiter:

```bash
# appsettings.json:
# {
#   "EmailSettings": {
#     "SmtpServer": "smtp.example.com"
#   }
# }

# Environment variable:
EmailSettings__SmtpServer=smtp.production.com
```

### In Docker

```dockerfile
ENV EmailSettings__SmtpServer=smtp.production.com
ENV EmailSettings__Port=587
```

## User Secrets (Development)

For storing sensitive data during development:

```bash
# Initialize user secrets
dotnet user-secrets init

# Set a secret
dotnet user-secrets set "EmailSettings:Password" "mypassword"

# List secrets
dotnet user-secrets list
```

```csharp
// Automatically loaded in Development environment
if (builder.Environment.IsDevelopment())
{
    builder.Configuration.AddUserSecrets<Program>();
}
```

## Azure Key Vault Integration

```csharp
// Install: Azure.Extensions.AspNetCore.Configuration.Secrets

builder.Configuration.AddAzureKeyVault(
    new Uri($"https://{keyVaultName}.vault.azure.net/"),
    new DefaultAzureCredential());
```

## Configuration Binding

### Bind to Objects

```csharp
var emailSettings = new EmailSettings();
builder.Configuration.GetSection("EmailSettings").Bind(emailSettings);
```

### Get and Bind

```csharp
var emailSettings = builder.Configuration
    .GetSection("EmailSettings")
    .Get<EmailSettings>();
```

## Best Practices

1. **Use the Options pattern**: Provides strongly-typed, validated configuration
2. **Validate configuration at startup**: Use `ValidateOnStart()` to fail fast
3. **Use appropriate options interface**:
   - `IOptions<T>` for singleton services
   - `IOptionsSnapshot<T>` for scoped services needing reload per request
   - `IOptionsMonitor<T>` for singleton services needing real-time updates
4. **Don't store secrets in appsettings.json**: Use User Secrets, Environment Variables, or Key Vault
5. **Use const for section names**: Prevents typos and enables refactoring
6. **Leverage environment-specific configs**: appsettings.{Environment}.json
7. **Document required settings**: Use XML comments or README
8. **Use default values**: Provide sensible defaults in options classes
9. **Keep configuration classes simple**: Just properties, no logic
10. **Test with different configurations**: Ensure app works in all environments

## Configuration in Tests

```csharp
var configuration = new ConfigurationBuilder()
    .AddInMemoryCollection(new Dictionary<string, string>
    {
        ["EmailSettings:SmtpServer"] = "smtp.test.com",
        ["EmailSettings:Port"] = "587",
        ["EmailSettings:FromAddress"] = "test@example.com"
    })
    .Build();

var options = Options.Create(configuration
    .GetSection("EmailSettings")
    .Get<EmailSettings>());

var service = new EmailService(options);
```

The .NET configuration system and Options pattern provide a robust, flexible way to manage application settings across different environments and sources.
