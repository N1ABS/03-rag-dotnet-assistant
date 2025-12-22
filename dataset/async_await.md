# async and await in C#

## Overview
async and await enable asynchronous programming without blocking threads.

## How It Works
- async marks a method as asynchronous
- await pauses execution until the awaited Task completes
- The thread is returned to the thread pool while waiting

## Common Mistakes
- Using async void instead of async Task
- Blocking async code using .Result or .Wait()
- Mixing synchronous and asynchronous code

## async void
async void should be avoided except for event handlers because:
- Exceptions cannot be awaited
- Errors crash the process

## Best Practices
- Use async all the way
- Prefer async Task or async Task<T>
- Avoid Task.Run in ASP.NET Core
