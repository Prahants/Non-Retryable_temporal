
import asyncio
from dataclasses import dataclass
from datetime import timedelta

from temporalio import activity, workflow
from temporalio.common import RetryPolicy
from temporalio.exceptions import ApplicationError


# ------------------------------------
# Payment Request Model
# ------------------------------------

@dataclass
class PaymentRequest:
    account_number: str
    amount: float
    demo_mode: str


# ------------------------------------
# Activity 1: Validate Payment
# ------------------------------------

@activity.defn
async def validate_payment(payment: PaymentRequest) -> str:

    print("\n[ACTIVITY] Validating payment...")

    if len(payment.account_number) != 10:
        raise ApplicationError(
            "Invalid account number",
            type="InvalidAccountNumber",
            non_retryable=True
        )

    if payment.amount <= 0:
        raise ApplicationError(
            "Invalid payment amount",
            type="InvalidPaymentAmount",
            non_retryable=True
        )

    print("[ACTIVITY] Payment validation successful")

    return "Payment details are valid"


# ------------------------------------
# Activity 2: Process Payment
# ------------------------------------

@activity.defn
async def process_payment(payment: PaymentRequest) -> str:

    info = activity.info()
    attempt = info.attempt

    print(f"\n[ACTIVITY] Processing payment - Attempt {attempt}")

    # Simulate temporary gateway failure
    if payment.demo_mode == "temporary" and attempt <= 2:

        print("[ACTIVITY] Payment gateway temporarily unavailable")

        raise ApplicationError(
            "Temporary payment gateway failure",
            type="PaymentGatewayUnavailable"
        )

    print("[ACTIVITY] Payment processed successfully")

    return f"Payment of Rs. {payment.amount} successful"


# ------------------------------------
# Temporal Workflow
# ------------------------------------

@workflow.defn
class PaymentWorkflow:

    @workflow.run
    async def run(self, payment: PaymentRequest) -> str:

        workflow.logger.info("Payment workflow started")

        retry_policy = RetryPolicy(
            initial_interval=timedelta(seconds=2),
            backoff_coefficient=1.0,
            maximum_interval=timedelta(seconds=2),
            maximum_attempts=4
        )

        # Step 1: Validate payment
        await workflow.execute_activity(
            validate_payment,
            payment,
            start_to_close_timeout=timedelta(seconds=10),
            retry_policy=retry_policy
        )

        # Step 2: Process payment
        result = await workflow.execute_activity(
            process_payment,
            payment,
            start_to_close_timeout=timedelta(seconds=10),
            retry_policy=retry_policy
        )

        workflow.logger.info("Payment workflow completed")

        return result
