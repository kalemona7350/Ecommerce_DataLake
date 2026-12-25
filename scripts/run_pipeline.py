
import subprocess
import sys
from pathlib import Path
from datetime import datetime

# -------------------------------------------
# 1. PROJECT LOCATIONS
# -------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

SCRIPTS_DIR = BASE_DIR / "scripts"

LOG_DIR = BASE_DIR / "documentation" / "logs"

LOG_DIR.mkdir(parents=True, exist_ok=True)

LOG_FILE = LOG_DIR / "pipeline_execution.log"

# -------------------------------------------
# 2. PIPELINE TASKS
# -------------------------------------------

PIPELINE_TASKS = [
    {
        "name": "Validate source data",
        "script": "validate_source_data.py"
    },
    {
        "name": "Clean processed data",
        "script": "clean_processed_data.py"
    },
    {
        "name": "Transform customer orders",
        "script": "transform_customer_orders.py"
    },
    {
        "name": "Create SQLite database",
        "script": "create_sqlite_database.py"
    },
    {
        "name": "Create warehouse tables",
        "script": "create_day7_warehouse.py"
    },
    {
        "name": "Run SCD Type 1 and Type 2",
        "script": "day12_scd_type1_type2.py"
    }
]

# -------------------------------------------
# 3. LOGGING FUNCTION
# -------------------------------------------

def write_log(message):

    current_time = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    log_message = f"[{current_time}] {message}"

    print(log_message)

    with open(
        LOG_FILE,
        "a",
        encoding="utf-8"
    ) as file:

        file.write(log_message + "\n")

# -------------------------------------------
# 4. RUN ONE PIPELINE TASK
# -------------------------------------------

def run_task(task):

    task_name = task["name"]

    script_name = task["script"]

    script_path = SCRIPTS_DIR / script_name

    write_log("")
    write_log("STARTING: " + task_name)

    # Check whether script exists
    if not script_path.exists():

        raise FileNotFoundError(
            f"Script not found: {script_path}"
        )

    # Run script using the same Python interpreter
    result = subprocess.run(
        [
            sys.executable,
            str(script_path)
        ],
        cwd=BASE_DIR,
        capture_output=True,
        text=True
    )

    # Save script output
    if result.stdout:

        write_log(
            "OUTPUT:\n" + result.stdout.strip()
        )

    if result.stderr:

        write_log(
            "ERROR OUTPUT:\n" + result.stderr.strip()
        )

    # Check success or failure
    if result.returncode != 0:

        raise RuntimeError(
            f"{task_name} failed. "
            f"Exit code: {result.returncode}"
        )

    write_log("SUCCESS: " + task_name)

# -------------------------------------------
# 5. MAIN PIPELINE
# -------------------------------------------

def main():

    write_log("=" * 50)

    write_log("ECOMMERCE DATA LAKE PIPELINE STARTED")

    try:

        total_tasks = len(PIPELINE_TASKS)

        for index, task in enumerate(
            PIPELINE_TASKS,
            start=1
        ):

            write_log(
                f"TASK {index} OF {total_tasks}"
            )

            run_task(task)

        write_log("")
        write_log(
            "ALL PIPELINE TASKS COMPLETED SUCCESSFULLY"
        )

    except Exception as error:

        write_log("")
        write_log("PIPELINE FAILED")
        write_log(str(error))

        sys.exit(1)

# -------------------------------------------
# 6. EXECUTE PIPELINE
# -------------------------------------------

if __name__ == "__main__":

    main()