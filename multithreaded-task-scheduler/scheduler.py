import queue, threading, time
from concurrent.futures import Future
from dataclasses import dataclass
from typing import Callable, Any

@dataclass
class Job:
    function: Callable[..., Any]
    args: tuple
    kwargs: dict
    future: Future

class TaskScheduler:
    """Fixed-size worker pool using a thread-safe queue."""
    def __init__(self, workers: int = 3):
        if workers < 1: raise ValueError("workers must be at least 1")
        self._queue=queue.Queue(); self._threads=[]; self._closed=False; self._lock=threading.Lock()
        for i in range(workers):
            t=threading.Thread(target=self._worker,name=f"worker-{i}",daemon=True); t.start(); self._threads.append(t)
    def submit(self, function: Callable[...,Any], *args, **kwargs) -> Future:
        with self._lock:
            if self._closed: raise RuntimeError("scheduler is shut down")
            future=Future(); self._queue.put(Job(function,args,kwargs,future)); return future
    def _worker(self):
        while True:
            job=self._queue.get()
            try:
                if job is None: return
                if job.future.set_running_or_notify_cancel():
                    try: job.future.set_result(job.function(*job.args,**job.kwargs))
                    except BaseException as exc: job.future.set_exception(exc)
            finally: self._queue.task_done()
    def shutdown(self, wait=True):
        with self._lock:
            if self._closed: return
            self._closed=True
            for _ in self._threads: self._queue.put(None)
        if wait:
            self._queue.join()
            for t in self._threads: t.join()
    def __enter__(self): return self
    def __exit__(self,*_): self.shutdown()

def sample_job(n):
    time.sleep(0.1); return f"completed task {n}"

if __name__=="__main__":
    with TaskScheduler(3) as scheduler:
        futures=[scheduler.submit(sample_job,n) for n in range(1,7)]
        for future in futures: print(future.result())
