# Entity Framework Core Migrations

## Overview

EF Core Migrations provide a way to incrementally update the database schema to keep it in sync with your application's data model while preserving existing data.

## Creating Migrations

### Add Your First Migration

After defining your entities and DbContext:

```bash
# .NET CLI
dotnet ef migrations add InitialCreate

# Package Manager Console
Add-Migration InitialCreate
```

This creates a migration file in the `Migrations` folder:

```csharp
public partial class InitialCreate : Migration
{
    protected override void Up(MigrationBuilder migrationBuilder)
    {
        migrationBuilder.CreateTable(
            name: "Products",
            columns: table => new
            {
                Id = table.Column<int>(nullable: false)
                    .Annotation("SqlServer:Identity", "1, 1"),
                Name = table.Column<string>(maxLength: 100, nullable: false),
                Price = table.Column<decimal>(type: "decimal(18,2)", nullable: false)
            },
            constraints: table =>
            {
                table.PrimaryKey("PK_Products", x => x.Id);
            });
    }

    protected override void Down(MigrationBuilder migrationBuilder)
    {
        migrationBuilder.DropTable(name: "Products");
    }
}
```

### Add Subsequent Migrations

```bash
dotnet ef migrations add AddProductCategory
```

## Applying Migrations

### Update Database

```bash
# Apply all pending migrations
dotnet ef database update

# Apply to specific migration
dotnet ef database update AddProductCategory

# Rollback to previous migration
dotnet ef database update PreviousMigrationName
```

### At Runtime (Code)

```csharp
public class Program
{
    public static async Task Main(string[] args)
    {
        var host = CreateHostBuilder(args).Build();
        
        using (var scope = host.Services.CreateScope())
        {
            var context = scope.ServiceProvider.GetRequiredService<AppDbContext>();
            await context.Database.MigrateAsync(); // Apply pending migrations
        }
        
        await host.RunAsync();
    }
}
```

### Conditional Migration

```csharp
public static async Task ApplyMigrations(AppDbContext context)
{
    var pendingMigrations = await context.Database.GetPendingMigrationsAsync();
    
    if (pendingMigrations.Any())
    {
        Console.WriteLine($"Applying {pendingMigrations.Count()} migrations...");
        await context.Database.MigrateAsync();
        Console.WriteLine("Migrations applied successfully");
    }
    else
    {
        Console.WriteLine("Database is up to date");
    }
}
```

## Migration Commands

### List Migrations

```bash
# Show all migrations
dotnet ef migrations list

# Show applied migrations
dotnet ef migrations list --connection "YourConnectionString"
```

### Remove Last Migration

```bash
# Remove the last migration (must not be applied to database)
dotnet ef migrations remove
```

### Generate SQL Script

```bash
# Generate SQL for all migrations
dotnet ef migrations script

# Generate SQL from specific migration
dotnet ef migrations script AddProductCategory

# Generate SQL between two migrations
dotnet ef migrations script OldMigration NewMigration

# Generate idempotent script (safe to run multiple times)
dotnet ef migrations script --idempotent

# Output to file
dotnet ef migrations script -o migration.sql
```

## Customizing Migrations

### Manual Modifications

You can edit generated migrations:

```csharp
protected override void Up(MigrationBuilder migrationBuilder)
{
    migrationBuilder.CreateTable(
        name: "Products",
        columns: table => new
        {
            Id = table.Column<int>(nullable: false)
                .Annotation("SqlServer:Identity", "1, 1"),
            Name = table.Column<string>(maxLength: 100, nullable: false),
            Price = table.Column<decimal>(type: "decimal(18,2)", nullable: false),
            CreatedAt = table.Column<DateTime>(nullable: false, defaultValueSql: "GETUTCDATE()")
        },
        constraints: table =>
        {
            table.PrimaryKey("PK_Products", x => x.Id);
        });
    
    // Add custom SQL
    migrationBuilder.Sql(@"
        CREATE INDEX IX_Products_Name_Price 
        ON Products (Name, Price) 
        INCLUDE (CreatedAt)
    ");
    
    // Seed data
    migrationBuilder.InsertData(
        table: "Products",
        columns: new[] { "Name", "Price", "CreatedAt" },
        values: new object[] { "Sample Product", 9.99m, DateTime.UtcNow });
}
```

### Raw SQL Operations

```csharp
protected override void Up(MigrationBuilder migrationBuilder)
{
    // Create stored procedure
    migrationBuilder.Sql(@"
        CREATE PROCEDURE GetExpensiveProducts
            @minPrice DECIMAL(18,2)
        AS
        BEGIN
            SELECT * FROM Products WHERE Price > @minPrice
        END
    ");
    
    // Create view
    migrationBuilder.Sql(@"
        CREATE VIEW ActiveProducts AS
        SELECT * FROM Products WHERE IsActive = 1
    ");
    
    // Create trigger
    migrationBuilder.Sql(@"
        CREATE TRIGGER TR_Products_UpdatedAt
        ON Products
        AFTER UPDATE
        AS
        BEGIN
            UPDATE Products
            SET UpdatedAt = GETUTCDATE()
            FROM Products p
            INNER JOIN inserted i ON p.Id = i.Id
        END
    ");
}

protected override void Down(MigrationBuilder migrationBuilder)
{
    migrationBuilder.Sql("DROP PROCEDURE IF EXISTS GetExpensiveProducts");
    migrationBuilder.Sql("DROP VIEW IF EXISTS ActiveProducts");
    migrationBuilder.Sql("DROP TRIGGER IF EXISTS TR_Products_UpdatedAt");
}
```

## Data Seeding in Migrations

### Using HasData

In OnModelCreating:

```csharp
protected override void OnModelCreating(ModelBuilder modelBuilder)
{
    modelBuilder.Entity<Category>().HasData(
        new Category { Id = 1, Name = "Electronics" },
        new Category { Id = 2, Name = "Clothing" },
        new Category { Id = 3, Name = "Books" }
    );
}
```

### Migration-Based Seeding

```csharp
protected override void Up(MigrationBuilder migrationBuilder)
{
    migrationBuilder.InsertData(
        table: "Categories",
        columns: new[] { "Id", "Name" },
        values: new object[,]
        {
            { 1, "Electronics" },
            { 2, "Clothing" },
            { 3, "Books" }
        });
}
```

## Handling Complex Scenarios

### Renaming Columns

```csharp
protected override void Up(MigrationBuilder migrationBuilder)
{
    migrationBuilder.RenameColumn(
        name: "Name",
        table: "Products",
        newName: "ProductName");
}
```

### Data Transformation

```csharp
protected override void Up(MigrationBuilder migrationBuilder)
{
    // Add new column
    migrationBuilder.AddColumn<string>(
        name: "FullName",
        table: "Users",
        nullable: true);
    
    // Migrate data
    migrationBuilder.Sql(@"
        UPDATE Users 
        SET FullName = FirstName + ' ' + LastName
    ");
    
    // Make non-nullable
    migrationBuilder.AlterColumn<string>(
        name: "FullName",
        table: "Users",
        nullable: false);
    
    // Drop old columns
    migrationBuilder.DropColumn(name: "FirstName", table: "Users");
    migrationBuilder.DropColumn(name: "LastName", table: "Users");
}
```

### Splitting Tables

```csharp
protected override void Up(MigrationBuilder migrationBuilder)
{
    // Create new table
    migrationBuilder.CreateTable(
        name: "ProductDetails",
        columns: table => new
        {
            ProductId = table.Column<int>(nullable: false),
            Description = table.Column<string>(nullable: true),
            Specifications = table.Column<string>(nullable: true)
        },
        constraints: table =>
        {
            table.PrimaryKey("PK_ProductDetails", x => x.ProductId);
            table.ForeignKey(
                name: "FK_ProductDetails_Products",
                column: x => x.ProductId,
                principalTable: "Products",
                principalColumn: "Id",
                onDelete: ReferentialAction.Cascade);
        });
    
    // Move data
    migrationBuilder.Sql(@"
        INSERT INTO ProductDetails (ProductId, Description, Specifications)
        SELECT Id, Description, Specifications FROM Products
    ");
    
    // Drop old columns
    migrationBuilder.DropColumn(name: "Description", table: "Products");
    migrationBuilder.DropColumn(name: "Specifications", table: "Products");
}
```

## Migration Bundles (.NET 6+)

Create self-contained migration executables:

```bash
# Create bundle
dotnet ef migrations bundle

# Create for specific runtime
dotnet ef migrations bundle --runtime linux-x64

# Execute bundle
./efbundle --connection "YourConnectionString"
```

## Multiple DbContexts

```bash
# Specify DbContext
dotnet ef migrations add InitialCreate --context AppDbContext

# Update specific context
dotnet ef database update --context AppDbContext
```

## Best Practices

### Development Workflow

1. **Make model changes**
2. **Add migration**: `dotnet ef migrations add DescriptiveName`
3. **Review generated code**: Check the migration file
4. **Test locally**: Apply to local database
5. **Commit migration files**: Include in source control
6. **Apply in production**: Use deployment scripts or bundles

### Naming Conventions

Use descriptive names:
- ✅ `AddProductCategory`
- ✅ `AddIndexOnOrderDate`
- ✅ `RenameUserNameToDisplayName`
- ❌ `Update1`
- ❌ `Fix`

### Version Control

Always commit:
- Migration files (`*.cs`)
- ModelSnapshot file (`*ModelSnapshot.cs`)

### Production Deployment

#### Option 1: SQL Scripts
```bash
dotnet ef migrations script --idempotent -o migration.sql
# Review and apply script manually
```

#### Option 2: Migration Bundles
```bash
dotnet ef migrations bundle --self-contained
# Deploy and run bundle
```

#### Option 3: Runtime Migration
```csharp
// Apply on startup (use with caution in production)
await context.Database.MigrateAsync();
```

### Team Collaboration

1. **Pull before creating migrations**: Avoid conflicts
2. **Communicate database changes**: Notify team members
3. **Don't modify applied migrations**: Create new ones instead
4. **Resolve conflicts early**: Merge migration changes promptly

### Safety Measures

1. **Backup before migration**: Always backup production databases
2. **Test migrations**: Apply to staging environment first
3. **Use idempotent scripts**: Safe for multiple executions
4. **Plan rollback strategy**: Know how to revert if needed
5. **Monitor application**: Check for errors after migration

### Performance Considerations

1. **Create indexes**: Add appropriate indexes for queries
2. **Avoid long transactions**: Split large migrations if needed
3. **Consider downtime**: Some operations require maintenance windows
4. **Test with production-like data**: Ensure migrations perform well at scale

## Troubleshooting

### Migration Already Applied

```bash
# Force remove last migration
dotnet ef migrations remove --force
```

### Reset Database

```bash
# Drop and recreate (Development only!)
dotnet ef database drop
dotnet ef database update
```

### Check Migration Status

```bash
dotnet ef migrations list
```

### Resolve Conflicts

If two developers create migrations:
1. Keep both migration files
2. Manually merge if needed
3. Update ModelSnapshot
4. Test thoroughly

## Common Issues

### Pending Model Changes

If you see "pending model changes":
```bash
dotnet ef migrations add FixPendingChanges
```

### Connection String Issues

Specify connection string:
```bash
dotnet ef database update --connection "YourConnectionString"
```

### DbContext Not Found

Specify startup project:
```bash
dotnet ef migrations add MigrationName --startup-project ../WebApi
```

EF Core Migrations provide a robust system for managing database schema changes, enabling safe and controlled evolution of your database alongside your application code.
