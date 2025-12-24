# C# Records and Pattern Matching

## Records

Records are reference types introduced in C# 9.0 designed for immutable data models with value-based equality.

### Basic Record Declaration

```csharp
// Positional record (C# 9.0+)
public record Person(string FirstName, string LastName, int Age);

// Traditional property syntax
public record Person
{
    public string FirstName { get; init; }
    public string LastName { get; init; }
    public int Age { get; init; }
}
```

### Record Features

#### Value-Based Equality

Records use value-based equality instead of reference equality:

```csharp
var person1 = new Person("John", "Doe", 30);
var person2 = new Person("John", "Doe", 30);

Console.WriteLine(person1 == person2); // True
Console.WriteLine(person1.Equals(person2)); // True
```

#### With-Expressions (Non-destructive Mutation)

Create a new record with modified properties:

```csharp
var person = new Person("John", "Doe", 30);
var olderPerson = person with { Age = 31 };

Console.WriteLine(person.Age); // 30
Console.WriteLine(olderPerson.Age); // 31
```

#### Deconstruction

Records support deconstruction:

```csharp
var person = new Person("John", "Doe", 30);
var (firstName, lastName, age) = person;

Console.WriteLine(firstName); // John
```

#### Built-in ToString

Records provide a meaningful ToString implementation:

```csharp
var person = new Person("John", "Doe", 30);
Console.WriteLine(person); // Person { FirstName = John, LastName = Doe, Age = 30 }
```

### Record Structs (C# 10.0+)

Value-type records:

```csharp
public record struct Point(int X, int Y);

var p1 = new Point(1, 2);
var p2 = p1 with { Y = 3 };
```

### Readonly Record Structs

```csharp
public readonly record struct Point(int X, int Y);
```

### Record Inheritance

Records can inherit from other records:

```csharp
public record Person(string FirstName, string LastName);
public record Employee(string FirstName, string LastName, string EmployeeId) 
    : Person(FirstName, LastName);

var employee = new Employee("John", "Doe", "E123");
```

## Pattern Matching

Pattern matching provides concise syntax for testing values and extracting data.

### Type Pattern

```csharp
public string GetDescription(object obj)
{
    if (obj is string text)
    {
        return $"String of length {text.Length}";
    }
    return "Not a string";
}
```

### Constant Pattern

```csharp
public bool IsWeekend(DayOfWeek day) => day is DayOfWeek.Saturday or DayOfWeek.Sunday;
```

### Relational Patterns (C# 9.0+)

```csharp
public string GetAgeGroup(int age) => age switch
{
    < 13 => "Child",
    < 20 => "Teenager",
    < 65 => "Adult",
    _ => "Senior"
};
```

### Logical Patterns (C# 9.0+)

Combine patterns with `and`, `or`, and `not`:

```csharp
public bool IsValidAge(int age) => age is >= 0 and <= 120;

public bool IsWeekday(DayOfWeek day) => day is not (DayOfWeek.Saturday or DayOfWeek.Sunday);

public string Classify(int number) => number switch
{
    < 0 => "Negative",
    0 => "Zero",
    > 0 and < 10 => "Single digit positive",
    >= 10 and < 100 => "Double digit positive",
    _ => "Large positive"
};
```

### Property Pattern

```csharp
public decimal GetDiscount(Order order) => order switch
{
    { Items.Count: > 10 } => 0.1m,
    { Total: > 1000 } => 0.05m,
    _ => 0
};

// Nested property patterns
public bool IsExpensiveLargeOrder(Order order) => order is 
{
    Total: > 1000,
    Customer.Type: CustomerType.Premium
};
```

### Positional Pattern

Works with deconstruction:

```csharp
public record Point(int X, int Y);

public string GetQuadrant(Point point) => point switch
{
    (0, 0) => "Origin",
    (> 0, > 0) => "Quadrant I",
    (< 0, > 0) => "Quadrant II",
    (< 0, < 0) => "Quadrant III",
    (> 0, < 0) => "Quadrant IV",
    _ => "On axis"
};
```

### Tuple Pattern

```csharp
public string GetDirection((int dx, int dy) vector) => vector switch
{
    (0, 1) => "North",
    (1, 0) => "East",
    (0, -1) => "South",
    (-1, 0) => "West",
    _ => "Unknown"
};
```

### List Patterns (C# 11.0+)

```csharp
public string DescribeList(int[] numbers) => numbers switch
{
    [] => "Empty",
    [var single] => $"Single element: {single}",
    [var first, var second] => $"Two elements: {first}, {second}",
    [var first, .., var last] => $"First: {first}, Last: {last}",
    _ => "Multiple elements"
};

// Match specific patterns
public bool StartsWithZero(int[] numbers) => numbers is [0, ..];
public bool EndsWithOne(int[] numbers) => numbers is [.., 1];
```

### Discard Pattern

```csharp
public bool IsDefaultPoint(Point point) => point is (0, _) or (_, 0);
```

### Var Pattern

Captures the value:

```csharp
if (obj is var value)
{
    // value is always assigned, even if null
    Console.WriteLine(value);
}
```

## Switch Expressions (C# 8.0+)

More concise than switch statements:

```csharp
public string GetSeasonOld(int month)
{
    switch (month)
    {
        case 12:
        case 1:
        case 2:
            return "Winter";
        case 3:
        case 4:
        case 5:
            return "Spring";
        case 6:
        case 7:
        case 8:
            return "Summer";
        case 9:
        case 10:
        case 11:
            return "Fall";
        default:
            throw new ArgumentException("Invalid month");
    }
}

// With switch expression
public string GetSeason(int month) => month switch
{
    12 or 1 or 2 => "Winter",
    3 or 4 or 5 => "Spring",
    6 or 7 or 8 => "Summer",
    9 or 10 or 11 => "Fall",
    _ => throw new ArgumentException("Invalid month")
};
```

## Practical Examples

### Discriminated Union Pattern

```csharp
public abstract record Result;
public record Success(string Message) : Result;
public record Failure(string Error) : Result;
public record NotFound() : Result;

public string HandleResult(Result result) => result switch
{
    Success(var message) => $"Success: {message}",
    Failure(var error) => $"Error: {error}",
    NotFound => "Resource not found",
    _ => "Unknown result"
};
```

### Complex Pattern Matching

```csharp
public record Order(int Id, decimal Total, List<OrderItem> Items, Customer Customer);
public record Customer(string Name, CustomerType Type);

public string ProcessOrder(Order order) => order switch
{
    { Total: > 10000, Customer.Type: CustomerType.Premium } 
        => "High-value premium customer order - Priority processing",
    
    { Total: > 5000 } and { Items.Count: > 20 }
        => "Large bulk order - Warehouse notification",
    
    { Customer.Type: CustomerType.New, Items.Count: 1 }
        => "First-time single item order - Send welcome email",
    
    { Total: < 50 }
        => "Small order - Standard processing",
    
    _ => "Regular order processing"
};
```

### State Machine

```csharp
public record State;
public record Idle() : State;
public record Running(string TaskName) : State;
public record Paused(string TaskName, int Progress) : State;
public record Completed(string TaskName, DateTime FinishedAt) : State;

public string GetStatusMessage(State state) => state switch
{
    Idle => "System is idle",
    Running(var task) => $"Running: {task}",
    Paused(var task, var progress) => $"Paused: {task} at {progress}%",
    Completed(var task, var time) => $"Completed {task} at {time}",
    _ => "Unknown state"
};
```

## Best Practices

### Records
1. **Use records for immutable data models**: DTOs, value objects, configuration
2. **Prefer positional syntax for simple records**: More concise
3. **Use init-only properties**: Ensures immutability
4. **Consider record structs for small value types**: Better performance
5. **Leverage with-expressions**: Cleaner than creating new instances manually

### Pattern Matching
1. **Prefer pattern matching over type checking**: More expressive and safer
2. **Use switch expressions**: More concise than switch statements
3. **Leverage relational and logical patterns**: Reduce boilerplate
4. **Always include a default case**: Use `_` to handle unexpected values
5. **Combine patterns for complex logic**: Use `and`, `or`, `not`
6. **Use property patterns for clean object inspection**: Avoid null checks and casts

## Performance Considerations

- Records have slight overhead compared to structs for equality checks
- Record structs are stack-allocated (better performance for small data)
- Pattern matching is optimized by the compiler
- Switch expressions generate efficient IL code
- Use record structs for frequently allocated small objects

Records and pattern matching make C# code more expressive, safer, and easier to maintain, especially when working with immutable data and complex conditional logic.
