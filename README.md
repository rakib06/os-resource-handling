Sure. If your goal is to **learn Python threading properly**, here’s a realistic example where:

* A `.csv` file is read.
* Each row is processed by a worker thread.
* We have **global variables** and **local variables**.
* A dummy processing function simulates work.
* Threads safely update shared global statistics using `Lock`.
* Final output shows results clearly.
* `ThreadPoolExecutor` is used because it is cleaner than manually creating `Thread` objects.

```python
import csv
import time
import random
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed


# ============================================================
# GLOBAL VARIABLES
# ============================================================

TOTAL_PROCESSED = 0
TOTAL_SUCCESS = 0
TOTAL_FAILED = 0

# Lock protects shared global variables
counter_lock = threading.Lock()


# ============================================================
# DUMMY FUNCTION
# ============================================================

def dummy_processing(row):
    """
    Simulates some CPU/I/O work.

    row is local to this function.
    """

    # LOCAL VARIABLES
    customer_id = row["customer_id"]
    amount = float(row["amount"])

    # Simulate some processing time
    time.sleep(random.uniform(0.5, 1.5))

    # Dummy business logic
    if amount >= 500:
        status = "HIGH_VALUE"
    else:
        status = "NORMAL"

    return {
        "customer_id": customer_id,
        "amount": amount,
        "status": status
    }


# ============================================================
# THREAD WORKER
# ============================================================

def process_row(row):
    """
    Function executed by each thread.
    """

    global TOTAL_PROCESSED
    global TOTAL_SUCCESS
    global TOTAL_FAILED

    # LOCAL VARIABLE
    thread_name = threading.current_thread().name

    try:
        result = dummy_processing(row)

        # Safely update global variables
        with counter_lock:
            TOTAL_PROCESSED += 1
            TOTAL_SUCCESS += 1

        print(
            f"[{thread_name}] "
            f"Customer={result['customer_id']} | "
            f"Amount={result['amount']} | "
            f"Status={result['status']}"
        )

        return result

    except Exception as error:

        with counter_lock:
            TOTAL_PROCESSED += 1
            TOTAL_FAILED += 1

        print(
            f"[{thread_name}] "
            f"FAILED | Error={error}"
        )

        return None


# ============================================================
# CSV READER
# ============================================================

def read_csv(filename):

    rows = []

    with open(filename, "r", newline="") as file:

        reader = csv.DictReader(file)

        for row in reader:
            rows.append(row)

    return rows


# ============================================================
# MAIN FUNCTION
# ============================================================

def main():

    # LOCAL VARIABLES
    filename = "customers.csv"
    number_of_threads = 4

    print("=" * 60)
    print("CSV MULTI-THREAD PROCESSOR")
    print("=" * 60)

    # Read CSV
    rows = read_csv(filename)

    print(f"Total rows found: {len(rows)}")
    print(f"Number of threads: {number_of_threads}")
    print("-" * 60)

    # Create Thread Pool
    with ThreadPoolExecutor(
        max_workers=number_of_threads,
        thread_name_prefix="Worker"
    ) as executor:

        futures = []

        # Submit each row to thread pool
        for row in rows:
            future = executor.submit(process_row, row)
            futures.append(future)

        # Wait for all threads
        for future in as_completed(futures):
            future.result()

    # ========================================================
    # FINAL OUTPUT
    # ========================================================

    print("\n" + "=" * 60)
    print("PROCESSING COMPLETED")
    print("=" * 60)

    print(f"Total Processed : {TOTAL_PROCESSED}")
    print(f"Successful      : {TOTAL_SUCCESS}")
    print(f"Failed          : {TOTAL_FAILED}")

    print("=" * 60)


# ============================================================
# PROGRAM ENTRY POINT
# ============================================================

if __name__ == "__main__":
    main()
```

### Example `customers.csv`

Create a file named `customers.csv`:

```csv
customer_id,amount
C001,100
C002,750
C003,250
C004,1200
C005,300
C006,900
C007,50
C008,1500
```

### Example output

Because threads execute concurrently, the order can change:

```text
============================================================
CSV MULTI-THREAD PROCESSOR
============================================================
Total rows found: 8
Number of threads: 4
------------------------------------------------------------
[Worker_1] Customer=C002 | Amount=750.0 | Status=HIGH_VALUE
[Worker_3] Customer=C004 | Amount=1200.0 | Status=HIGH_VALUE
[Worker_0] Customer=C001 | Amount=100.0 | Status=NORMAL
[Worker_2] Customer=C003 | Amount=250.0 | Status=NORMAL
[Worker_1] Customer=C005 | Amount=300.0 | Status=NORMAL
[Worker_3] Customer=C006 | Amount=900.0 | Status=HIGH_VALUE
[Worker_0] Customer=C007 | Amount=50.0 | Status=NORMAL
[Worker_2] Customer=C008 | Amount=1500.0 | Status=HIGH_VALUE

============================================================
PROCESSING COMPLETED
============================================================
Total Processed : 8
Successful      : 8
Failed          : 0
============================================================
```

### The important threading concept

Think of it like this:

```text
                    CSV
                     |
        +------------+------------+
        |            |            |
        v            v            v
    Worker_0     Worker_1     Worker_2     Worker_3
        |            |            |            |
       C001         C002         C003         C004
        |            |            |            |
        +------------+------------+------------+
                     |
                     v
              Shared Global
               Counters
                     |
                  🔒 Lock
                     |
                     v
              Final Statistics
```

The interesting part is:

```python
with counter_lock:
    TOTAL_PROCESSED += 1
```

Without the `Lock`, multiple threads could modify the same global variable at nearly the same time, causing a **race condition**.

Also notice the difference:

```python
TOTAL_PROCESSED       # GLOBAL variable

customer_id           # LOCAL variable inside dummy_processing()

thread_name           # LOCAL variable inside process_row()

filename              # LOCAL variable inside main()
```

And `ThreadPoolExecutor` handles the actual thread management for us.

**One important point:** threads are particularly useful when the CSV processing involves **I/O-bound work** such as database queries, API calls, file operations, network requests, etc. If your dummy function is purely CPU-heavy Python code, threads generally won't give the same speedup because of Python's GIL.
