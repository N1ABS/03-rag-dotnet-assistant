# Garbage Collector (GC) in .NET

## Overview
The .NET Garbage Collector automatically manages memory by allocating
and releasing objects on the managed heap.

## Managed Heap
Objects are allocated on the managed heap and categorized by generations:
- Generation 0: short-lived objects
- Generation 1: medium-lived objects
- Generation 2: long-lived objects

## GC Triggers
Garbage collection may occur when:
- Allocation threshold is reached
- System is low on memory
- GC.Collect() is called explicitly (not recommended)

## Common Problems
- Memory leaks due to event handlers
- Large Object Heap (LOH) fragmentation
- Excessive allocations causing GC pressure

## Best Practices
- Avoid unnecessary allocations
- Use object pooling when appropriate
- Implement IDisposable correctly
- Avoid forcing garbage collection manually
