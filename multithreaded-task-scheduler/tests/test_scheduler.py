import unittest
from scheduler import TaskScheduler

class SchedulerTests(unittest.TestCase):
    def test_results(self):
        with TaskScheduler(2) as pool:
            futures=[pool.submit(lambda x:x*2,i) for i in range(5)]
            self.assertEqual([f.result() for f in futures],[0,2,4,6,8])
    def test_exception_propagates(self):
        def fail(): raise ValueError("expected")
        with TaskScheduler(1) as pool:
            future=pool.submit(fail)
            with self.assertRaises(ValueError): future.result()
    def test_shutdown_rejects_new_jobs(self):
        pool=TaskScheduler(1); pool.shutdown()
        with self.assertRaises(RuntimeError): pool.submit(lambda:None)

if __name__=="__main__": unittest.main()
