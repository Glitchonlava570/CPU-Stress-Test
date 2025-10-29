\
        """
        Safe CPU stress-test script (Python).

        - Runs CPU-bound workers for `duration_seconds`.
        - Monitors CPU utilization and, if available, temperature sensors.
        - Stops automatically if a temperature threshold is exceeded.
        - Use responsibly on test hardware only.
        """

        import multiprocessing as mp
        import time
        import os
        import sys

        try:
            import psutil
        except Exception:
            print("This script requires the 'psutil' package. Install it with: pip install -r requirements.txt")
            sys.exit(1)

        def cpu_worker(stop_event):
            # A tight CPU-bound loop doing harmless math.
            # Periodically checks stop_event to allow graceful exit.
            while not stop_event.is_set():
                s = 0
                # inner loop chunk to allow responsiveness to stop_event
                for i in range(200_000):
                    s += i * i
            return

        def get_cpu_temps():
            """Return a list of numeric temperatures (C) for CPU sensors, if available."""
            try:
                temps = psutil.sensors_temperatures()
                if not temps:
                    return []
                vals = []
                for key, entries in temps.items():
                    for e in entries:
                        if getattr(e, 'current', None) is not None:
                            vals.append(e.current)
                return vals
            except Exception:
                return []

        def print_status(start_time, duration):
            elapsed = time.time() - start_time
            cpu = psutil.cpu_percent(interval=1)  # blocks ~1s
            temps = get_cpu_temps()
            temp_str = f"{max(temps):.1f}°C" if temps else "N/A"
            print(f"[{elapsed:.0f}s/{duration}s] CPU%: {cpu:.1f} | Max temp: {temp_str}")

        def main(duration_seconds=60, temp_shutdown_c=85.0, use_all_cpus=True):
            cpu_count = psutil.cpu_count(logical=True) or os.cpu_count() or 1
            n_workers = cpu_count if use_all_cpus else max(1, cpu_count - 1)
            print(f"Starting safe CPU stress-test for {duration_seconds} seconds on {n_workers} worker(s).")
            print("Temperature shutdown threshold:", f"{temp_shutdown_c}°C" if temp_shutdown_c else "disabled")
            print("Press Ctrl+C to stop early.\n")

            manager = mp.Manager()
            stop_event = manager.Event()
            processes = []

            try:
                for _ in range(n_workers):
                    p = mp.Process(target=cpu_worker, args=(stop_event,))
                    p.start()
                    processes.append(p)

                start_time = time.time()
                while True:
                    # print status (this call blocks ~1s due to psutil.cpu_percent)
                    print_status(start_time, duration_seconds)

                    # check temps
                    temps = get_cpu_temps()
                    if temps and temp_shutdown_c and max(temps) >= temp_shutdown_c:
                        print(f"Temperature threshold reached ({max(temps):.1f}°C >= {temp_shutdown_c}°C). Stopping test.")
                        stop_event.set()
                        break

                    # check duration
                    if time.time() - start_time >= duration_seconds:
                        print("Requested duration elapsed. Stopping test.")
                        stop_event.set()
                        break

                    # small sleep before next status (cpu_percent already waited ~1s)
                    time.sleep(0.2)

            except KeyboardInterrupt:
                print("\nKeyboardInterrupt received — stopping workers...")
                stop_event.set()

            finally:
                # ensure processes exit
                for p in processes:
                    p.join(timeout=5)
                    if p.is_alive():
                        p.terminate()
                print("All workers stopped. Exiting.")

        if __name__ == "__main__":
            # Edit these defaults if you like:
            DURATION_SECONDS = 30     # how long to stress (seconds) — keep reasonable
            TEMP_SHUTDOWN_C = 85.0    # stop if a CPU temp >= this (set to 0 or None to disable)
            USE_ALL_CPUS = True       # use all logical CPUs (set False to leave 1 core free)

            main(duration_seconds=DURATION_SECONDS,
                 temp_shutdown_c=TEMP_SHUTDOWN_C,
                 use_all_cpus=USE_ALL_CPUS)
