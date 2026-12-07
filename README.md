# Non-Retryable vs. Retryable Errors in Temporal (Python)

A minimal Temporal Python SDK proof-of-concept demonstrating how `ApplicationError(..., non_retryable=True)` short-circuits an activity's `RetryPolicy`, compared to retryable errors that automatically retry across attempts.

## Project Structure

```text
.
├── payment_workflow.py   # Data model, activities, and PaymentWorkflow definition
├── worker.py             # Temporal worker listening on "payment-task-queue"
├── client.py             # CLI client to trigger workflows in different demo modes
├── requirements.txt      # Python dependencies (temporalio)
└── .gitignore            # Excludes venv/
```

## How It Works

### Workflow & Retry Policy (`payment_workflow.py`)

- **`PaymentRequest`**: Dataclass carrying `account_number` (`str`), `amount` (`float`), and `demo_mode` (`str`).
- **`PaymentWorkflow`**: Configures a `RetryPolicy` for both activities:
  - `initial_interval`: 2 seconds
  - `backoff_coefficient`: `1.0` (fixed 2-second delay)
  - `maximum_interval`: 2 seconds
  - `maximum_attempts`: `4`
  - `start_to_close_timeout`: 10 seconds per activity execution

### Activities

1. **`validate_payment`**
   - Checks that `account_number` has a length of 10 characters and `amount > 0`.
   - Raises `ApplicationError(..., non_retryable=True)` with type `InvalidAccountNumber` or `InvalidPaymentAmount` on failure.
   - Because `non_retryable=True` is set, Temporal **fails immediately on attempt 1** without applying the `RetryPolicy`.

2. **`process_payment`**
   - Inspects `activity.info().attempt`.
   - When `demo_mode == "temporary"` and `attempt <= 2`, raises a retryable `ApplicationError` (`type="PaymentGatewayUnavailable"`).
   - Temporal retries every 2 seconds until attempt 3 succeeds and returns `Payment of Rs. <amount> successful`.

### Worker & Client

- **`worker.py`**: Connects to the Temporal server at `localhost:7233`, registers `PaymentWorkflow`, `validate_payment`, and `process_payment` on the `payment-task-queue` task queue, and polls for tasks.
- **`client.py`**: Accepts a demo mode argument (`normal`, `temporary`, or `invalid`), builds a `PaymentRequest` (`amount=5000`), and executes `PaymentWorkflow.run` with a unique `payment-<uuid>` workflow ID.

## Prerequisites

- Python 3.10+ (tested in this repo with Python 3.13)
- A running local Temporal server on `localhost:7233` (for example, via the [Temporal CLI](https://docs.temporal.io/cli): `temporal server start-dev`)

## Setup

Create and activate a virtual environment, then install dependencies:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

> **Note:** If you are using the pre-existing `venv/` after moving or renaming the project directory, run `python -m pip ...` instead of `./venv/bin/pip` if the `pip` script's shebang points to an older path, or recreate `venv/`.

## Running the Demo

1. **Start a local Temporal server** (in terminal 1):

   ```bash
   temporal server start-dev
   ```

2. **Start the worker** (in terminal 2):

   ```bash
   python worker.py
   ```

3. **Run the client** (in terminal 3) in one of the three modes:

   - **Normal mode** (default — succeeds on the first attempt):

     ```bash
     python client.py normal
     # or simply: python client.py
     ```

   - **Temporary failure mode** (retries `process_payment` on attempts 1 and 2, succeeds on attempt 3):

     ```bash
     python client.py temporary
     ```

   - **Invalid input mode** (sends `account_number="123"`, triggers `non_retryable=True` in `validate_payment` and fails immediately without retries):

     ```bash
     python client.py invalid
     ```
