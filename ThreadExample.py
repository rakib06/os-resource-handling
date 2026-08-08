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
