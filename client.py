
import asyncio
import sys
import uuid

from temporalio.client import Client

from payment_workflow import (
    PaymentWorkflow,
    PaymentRequest
)


async def main():

    mode = sys.argv[1] if len(sys.argv) > 1 else "normal"

    if mode not in ["invalid", "temporary", "normal"]:
        print("Choose: invalid, temporary, or normal")
        return

    # Create payment request
    account_number = (
        "123"
        if mode == "invalid"
        else "1234567890"
    )

    payment = PaymentRequest(
        account_number=account_number,
        amount=5000,
        demo_mode=mode
    )

    # Connect to Temporal Server
    client = await Client.connect("localhost:7233")

    print("\n================================")
    print("     PAYMENT REQUEST")
    print("================================")
    print(f"Account: {payment.account_number}")
    print(f"Amount: Rs. {payment.amount}")
    print(f"Mode: {mode}")

    try:

        result = await client.execute_workflow(
            PaymentWorkflow.run,
            payment,
            id=f"payment-{uuid.uuid4()}",
            task_queue="payment-task-queue"
        )

        print("\nPAYMENT RESULT:", result)

    except Exception as error:

        print("\nPAYMENT WORKFLOW FAILED!")
        print("Reason:", error)


if __name__ == "__main__":
    asyncio.run(main())
