# Dependency Injection in .NET

## Overview
Dependency Injection (DI) is a design pattern used to achieve loose coupling
between classes.

## Built-in DI Container
ASP.NET Core includes a built-in dependency injection container.

## Service Lifetimes
- Transient: new instance every time
- Scoped: one instance per request
- Singleton: one instance for the application lifetime

## Common Issues
- Captive dependency (singleton depending on scoped service)
- Overusing singleton services
- Misunderstanding scoped lifetime

## Best Practices
- Depend on abstractions (interfaces)
- Use constructor injection
- Avoid service locator pattern
- Keep services stateless when possible
