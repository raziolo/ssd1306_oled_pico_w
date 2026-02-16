# This file is executed on every boot (including wake-boot from deepsleep)
import gc
import machine

# You can add setup code here that should run before main.py
print("Booting...")
gc.collect()
