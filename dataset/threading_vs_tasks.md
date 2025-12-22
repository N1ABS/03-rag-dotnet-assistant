# Threading vs Tasks in .NET

## Threads
Threads represent OS-level execution units.
They are expensive to create and manage.

## Tasks
Tasks represent asynchronous operations and are managed by the Task Scheduler.
They usually run on thread pool threads.

## Key Differences
- Threads are low-level
- Tasks are higher-level abstractions
- Tasks support continuations and composition

## When to Use Threads
- Long-running background work
- Fine-grained control over execution

## When to Use Tasks
- Asynchronous I/O operations
- Parallel processing
- Scalable server applications

## Best Practices
- Prefer Task over Thread
- Avoid manual thread management
- Use async/await with Tasks
