
import asyncio

from temporalio.client import Client
from temporalio.worker import Worker

from payment_workflow import (
    PaymentWorkflow,
    validate_payment,
    process_payment
)


async def main():

    # Connect to Temporal Server
    client = await Client.connect("localhost:7233")

    print("Connected to Temporal Server!")

    # Create Worker
    worker = Worker(
        client,
        task_queue="payment-task-queue",
        workflows=[PaymentWorkflow],
        activities=[
            validate_payment,
            process_payment
        ]
    )

    print("Payment Worker is running...")
    print("Waiting for payment requests...")

    await worker.run()


if __name__ == "__main__":
    asyncio.run(main())
