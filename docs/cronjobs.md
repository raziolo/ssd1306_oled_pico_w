# Cron Jobs Documentation (`core/cron.py`)

The `cron_manager` provides an asynchronous task scheduler for MicroPython.

## Key Components

### 1. CronJob
Represents a task with an interval, function, and tracking (success/failure).

### 2. CronManager
Manages the execution of all registered jobs.

## Usage

### Registering a Job
Jobs are typically registered in `main.py` using the global manager instance.

```python
from core import cron as cron_manager
from jobs.system_stats import report_stats
from jobs.message_sync import sync_messages

cron_manager.manager.add_job("SystemStats", 30, report_stats, args=(ui.context,))
cron_manager.manager.add_job("MessageSync", 20, sync_messages, args=(ui.context,))
cron_manager.manager.start()
```

### Job Location
Specific task logic should be placed in the `jobs/` directory. For example, `jobs/system_stats.py` handles periodic hardware monitoring and UI updates.
