import uasyncio as asyncio
import time
from core import time as time_manager

class CronJob:
    """Enterprise-grade Cron Job definition."""
    def __init__(self, name, interval, func, args=(), kwargs=None):
        self.name = name
        self.interval = interval # Seconds
        self.func = func
        self.args = args
        self.kwargs = kwargs if kwargs else {}
        self.last_run = 0
        self.failures = 0
        self.success_count = 0
        self.running = False

    async def run(self):
        """Execute the job with robust error handling and logging."""
        if self.running:
            print(f"[CRON] Skipping Job (already running): {self.name}")
            return

        self.running = True
        print(f"[CRON] Starting Job: {self.name}")
        try:
            # In MicroPython, the most robust way to handle both sync and async
            # is to check if the result of the call is a generator/coroutine.
            res = self.func(*self.args, **self.kwargs)
            if hasattr(res, "__iter__") or (hasattr(res, "send") and hasattr(res, "throw")):
                await res
            
            self.success_count += 1
            self.last_run = time.time()
            print(f"[CRON] Job Completed: {self.name} (Success: {self.success_count})")
        except Exception as e:
            self.failures += 1
            import sys
            # Print full exception details to stdout
            sys.print_exception(e)
            print(f"[CRON] !!! JOB FAILED: {self.name} | Error: {e}")
            # In a real enterprise app, we might write this to a log file or send an alert
        finally:
            self.running = False

class CronManager:
    """Manages multiple cron jobs in an async loop."""
    def __init__(self):
        self.jobs = []
        self._running = False

    def add_job(self, name, interval, func, args=(), kwargs=None):
        job = CronJob(name, interval, func, args, kwargs)
        self.jobs.append(job)
        return job

    async def _scheduler(self):
        print("[CRON] Scheduler Started")
        while self._running:
            now = time.time()
            for job in self.jobs:
                if now - job.last_run >= job.interval:
                    # Run job in background so it doesn't block the scheduler
                    asyncio.create_task(job.run())
            
            # Check every second
            await asyncio.sleep(1)

    def start(self):
        if not self._running:
            self._running = True
            asyncio.create_task(self._scheduler())

    def stop(self):
        self._running = False

# Global instance
manager = CronManager()
