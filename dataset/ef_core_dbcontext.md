# Entity Framework Core DbContext

## Overview
DbContext represents a session with the database and is the main class
for querying and saving data.

## Responsibilities
- Tracking entity changes
- Managing database connections
- Executing LINQ queries

## DbContext Lifetime
DbContext is NOT thread-safe and should be used with a scoped lifetime.

## Common Mistakes
- Sharing DbContext across threads
- Registering DbContext as singleton
- Long-lived DbContext instances

## Best Practices
- Register DbContext as scoped
- Use one DbContext per request
- Dispose DbContext properly
- Avoid async void with DbContext
