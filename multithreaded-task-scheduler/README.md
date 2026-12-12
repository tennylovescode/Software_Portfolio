# Multi-Threaded Task Scheduler

A Python task scheduler demonstrating concurrent execution with worker threads, a thread-safe queue, task states and graceful shutdown.

## Run
```bash
python -m scheduler
```

The example submits independent jobs to a fixed-size worker pool. The queue coordinates work distribution and `task_done()`/ `join()` ensure submitted jobs finish before shutdown.

## Test
```bash
python -m unittest discover -s tests -v
```
