import gc
import machine
import time
import uasyncio as asyncio

async def report_stats(ui_context):
    """A cron job function that updates system stats in the UI context."""
    print("[STATS] Starting system report...")
    try:
        gc.collect()
        free_mem = gc.mem_free()
        alloc_mem = gc.mem_alloc()
        uptime = time.ticks_ms() // 1000
        
        print(f"[STATS] Uptime: {uptime}s | Free Mem: {free_mem} bytes")
        
        # Update global UI state
        ui_context.set("free_mem", f"{free_mem // 1024}KB")
        ui_context.set("uptime", f"{uptime}s")
        
        # Simulate an enterprise health check
        if free_mem < 20000:
            print("[WARNING] Low Memory Detected!")
            ui_context.set("system_status", "Low Mem")
        else:
            ui_context.set("system_status", "Healthy")
            
        # Small sleep to yield
        await asyncio.sleep(0)
        
    except Exception as e:
        print(f"[STATS] Error in report_stats: {e}")
        raise e
