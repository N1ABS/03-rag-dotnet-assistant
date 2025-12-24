# LINQ and IQueryable in .NET

## Overview

LINQ (Language Integrated Query) is a powerful feature in .NET that provides query capabilities directly in C#. IQueryable is a key interface that enables deferred execution and expression tree-based queries.

## IEnumerable vs IQueryable

### IEnumerable<T>
- Used for in-memory collections
- Queries are executed locally using LINQ to Objects
- Entire collection is loaded into memory
- No query optimization by database providers

```csharp
IEnumerable<Product> products = context.Products.AsEnumerable();
var filtered = products.Where(p => p.Price > 100); // Executes in memory
```

### IQueryable<T>
- Used for remote data sources (databases)
- Queries are converted to expression trees
- Query is translated to SQL and executed on the server
- Only required data is loaded

```csharp
IQueryable<Product> products = context.Products;
var filtered = products.Where(p => p.Price > 100); // Translates to SQL WHERE clause
```

## Deferred Execution

LINQ queries use deferred execution, meaning the query is not executed until you enumerate the results:

```csharp
IQueryable<Customer> query = context.Customers
    .Where(c => c.IsActive)
    .OrderBy(c => c.Name);
    
// Query is not executed yet

foreach (var customer in query) // Execution happens here
{
    Console.WriteLine(customer.Name);
}
```

## Query Composition

You can build complex queries by composing simpler ones:

```csharp
var baseQuery = context.Orders
    .Where(o => o.OrderDate > DateTime.Now.AddDays(-30));

if (includeShipped)
{
    baseQuery = baseQuery.Where(o => o.Status == OrderStatus.Shipped);
}

var results = baseQuery.OrderBy(o => o.OrderDate).ToList(); // Executes here
```

## Expression Trees

IQueryable works with expression trees, which represent code as data structures:

```csharp
Expression<Func<Product, bool>> predicate = p => p.Price > 100;

// This can be analyzed and translated to SQL
IQueryable<Product> query = context.Products.Where(predicate);
```

## Performance Considerations

### Projection
Load only the data you need:

```csharp
// Bad - loads entire entity
var products = context.Products
    .Where(p => p.CategoryId == 1)
    .ToList();

// Good - loads only required fields
var products = context.Products
    .Where(p => p.CategoryId == 1)
    .Select(p => new { p.Name, p.Price })
    .ToList();
```

### Avoid Multiple Enumerations

```csharp
// Bad - query executes twice
var query = context.Products.Where(p => p.IsActive);
var count = query.Count(); // Executes
var items = query.ToList(); // Executes again

// Good - execute once
var items = context.Products.Where(p => p.IsActive).ToList();
var count = items.Count;
```

### AsNoTracking for Read-Only Queries

```csharp
var products = context.Products
    .AsNoTracking() // Disables change tracking for better performance
    .Where(p => p.CategoryId == 1)
    .ToList();
```

## Common LINQ Operators

### Filtering
- Where: Filters elements based on a predicate
- OfType: Filters elements by type

### Projection
- Select: Projects each element to a new form
- SelectMany: Flattens nested collections

### Ordering
- OrderBy/OrderByDescending: Sorts in ascending/descending order
- ThenBy/ThenByDescending: Additional sorting criteria

### Aggregation
- Count/LongCount: Counts elements
- Sum/Average/Min/Max: Aggregate functions
- Aggregate: Custom aggregation

### Set Operations
- Distinct: Removes duplicates
- Union/Intersect/Except: Set operations

### Joining
- Join: Inner join
- GroupJoin: Left outer join with grouping

## Best Practices

1. **Use IQueryable for database queries**: Let the database do the filtering and sorting
2. **Project early**: Use Select to load only required data
3. **Avoid mixing IQueryable and IEnumerable**: Converting to IEnumerable too early brings data into memory
4. **Be aware of query execution**: Understand when queries are actually executed
5. **Use AsNoTracking for read-only scenarios**: Improves performance when you don't need change tracking
6. **Avoid N+1 queries**: Use Include/ThenInclude for eager loading related data
7. **Test generated SQL**: Check what SQL is being generated to ensure efficiency

## Example: Complex Query

```csharp
var report = await context.Orders
    .Where(o => o.OrderDate >= startDate && o.OrderDate <= endDate)
    .Include(o => o.Customer)
    .Include(o => o.OrderItems)
        .ThenInclude(oi => oi.Product)
    .AsNoTracking()
    .Select(o => new OrderReportDto
    {
        OrderId = o.Id,
        CustomerName = o.Customer.Name,
        TotalAmount = o.OrderItems.Sum(oi => oi.Quantity * oi.UnitPrice),
        ItemCount = o.OrderItems.Count
    })
    .OrderByDescending(o => o.TotalAmount)
    .ToListAsync();
```

This query demonstrates efficient data loading, projection, and proper use of IQueryable for database queries.
