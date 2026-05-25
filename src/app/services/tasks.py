"""
Background task examples using Celery.
"""

import time
from typing import Any

from celery import current_task

from src.app.core.celery import celery_app
from src.app.core.logging import get_logger

logger = get_logger(__name__)


@celery_app.task(bind=True, name="process_data_task")  # type: ignore[untyped-decorator]
def process_data_task(data: dict[str, Any]) -> str:
    """
    Example task for processing data asynchronously.

    Args:
        data: Dictionary containing data to process

    Returns:
        Processing result
    """
    task_id = current_task.request.id

    try:
        logger.info(f"Starting data processing task: {task_id}")

        # Simulate processing time
        time.sleep(2)

        # Process the data
        processed_items = []
        for key, value in data.items():
            processed_item = f"Processed {key}: {value}"
            processed_items.append(processed_item)
            logger.info(f"Processed item: {processed_item}")

        logger.info(f"Completed data processing task: {task_id}")
        return f"Task {task_id} completed successfully"

    except Exception as e:
        logger.error(f"Error in data processing task {task_id}: {e}")
        raise


@celery_app.task(bind=True, name="send_email_task")  # type: ignore[untyped-decorator]
def send_email_task(
    to_email: str,
    subject: str,
    body: str,
    template_name: str | None = None,
    template_data: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """
    Example task for sending emails asynchronously.

    Args:
        to_email: Recipient email address
        subject: Email subject
        body: Email body content
        template_name: Optional email template name
        template_data: Optional template data

    Returns:
        Task result dictionary
    """
    task_id = current_task.request.id

    try:
        logger.info(f"Starting email sending task: {task_id}")

        # Simulate email sending time
        time.sleep(1)

        # In a real implementation, this would integrate with email service
        email_result = {
            "task_id": task_id,
            "to_email": to_email,
            "subject": subject,
            "template_name": template_name,
            "template_data": template_data,
            "sent_at": time.time(),
            "status": "sent",
        }

        logger.info(f"Email sent successfully: {task_id} to {to_email}")
        return email_result

    except Exception as e:
        logger.error(f"Error in email sending task {task_id}: {e}")
        raise


@celery_app.task(bind=True, name="generate_report_task")  # type: ignore[untyped-decorator]
def generate_report_task(
    report_type: str,
    parameters: dict[str, Any],
    output_format: str = "json",
) -> dict[str, Any]:
    """
    Example task for generating reports asynchronously.

    Args:
        report_type: Type of report to generate
        parameters: Report generation parameters
        output_format: Output format (json, csv, pdf)

    Returns:
        Task result dictionary
    """
    task_id = current_task.request.id

    try:
        logger.info(f"Starting report generation task: {task_id}")

        # Simulate report generation time
        time.sleep(3)

        # Simulate report generation
        report_data = {
            "task_id": task_id,
            "report_type": report_type,
            "parameters": parameters,
            "output_format": output_format,
            "generated_at": time.time(),
            "file_size": len(str(parameters)) * 1024,  # Simulated file size
            "status": "completed",
        }

        logger.info(f"Report generated successfully: {task_id}")
        return report_data

    except Exception as e:
        logger.error(f"Error in report generation task {task_id}: {e}")
        raise


@celery_app.task(bind=True, name="cleanup_task")  # type: ignore[untyped-decorator]
def cleanup_task(
    resource_type: str,
    older_than_days: int = 30,
) -> dict[str, Any]:
    """
    Example task for cleaning up old resources.

    Args:
        resource_type: Type of resource to clean up
        older_than_days: Age threshold in days

    Returns:
        Task result dictionary
    """
    task_id = current_task.request.id

    try:
        logger.info(f"Starting cleanup task: {task_id}")

        # Simulate cleanup time
        time.sleep(1)

        # Simulate cleanup process
        cleanup_result = {
            "task_id": task_id,
            "resource_type": resource_type,
            "older_than_days": older_than_days,
            "cleaned_items": 42,  # Simulated count
            "cleaned_at": time.time(),
            "status": "completed",
        }

        logger.info(f"Cleanup completed successfully: {task_id}")
        return cleanup_result

    except Exception as e:
        logger.error(f"Error in cleanup task {task_id}: {e}")
        raise


# Task chaining example
@celery_app.task(bind=True, name="chained_task_1")  # type: ignore[untyped-decorator]
def chained_task_1(data: str) -> str:
    """First task in a chain."""
    task_id = current_task.request.id
    logger.info(f"Executing chained task 1: {task_id}")

    # Process and return result for next task
    result = f"Processed by task 1: {data}"
    logger.info(f"Chained task 1 completed: {task_id}")
    return result


@celery_app.task(bind=True, name="chained_task_2")  # type: ignore[untyped-decorator]
def chained_task_2(previous_result: str) -> str:
    """Second task in a chain, receives result from task 1."""
    task_id = current_task.request.id
    logger.info(f"Executing chained task 2: {task_id}")
    logger.info(f"Received from task 1: {previous_result}")

    # Process the result from previous task
    final_result = f"Final result: {previous_result} -> processed by task 2"
    logger.info(f"Chained task 2 completed: {task_id}")
    return final_result


# Example of task chaining
def create_task_chain(data: str) -> Any:
    """
    Create a chain of tasks where output of one feeds into next.
    """
    from celery import chain

    # Create task chain: task1 -> task2
    task_chain = chain(chained_task_1.s(data), chained_task_2.s())

    return task_chain()


# Example of task group (parallel execution)
def create_task_group(data_items: list[str]) -> Any:
    """
    Create a group of tasks that run in parallel.
    """
    from celery import group

    # Create task group with multiple instances of the same task
    task_group = group(
        process_data_task.s({"item": item, "type": "parallel"}) for item in data_items
    )

    return task_group()
