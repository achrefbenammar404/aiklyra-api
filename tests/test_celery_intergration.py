import pytest
import time
from unittest.mock import patch
from fastapi.testclient import TestClient
from celery.result import AsyncResult
from src.main import app  # Import your FastAPI app
from src.celery_app import celery_app

client = TestClient(app)


@pytest.fixture
def mock_celery_task():
    """Mock Celery task submission and result retrieval."""
    with patch.object(celery_app, "send_task") as mock_send_task:
        mock_task = patch("celery.result.AsyncResult", autospec=True).start()
        mock_send_task.return_value.id = "mock_job_id"
        yield mock_send_task, mock_task
        patch.stopall()


def test_submit_conversation(mock_celery_task):
    """Test that job submission returns a valid job ID."""
    response = client.post("/analyse-conversation", json={"text": "Test conversation"})
    assert response.status_code == 200
    assert "job_id" in response.json()
    assert response.json()["job_id"] == "mock_job_id"


def test_get_job_status_pending(mock_celery_task):
    """Test that a pending job status returns estimated wait time."""
    _, mock_task = mock_celery_task
    mock_task.return_value.status = "PENDING"
    
    with patch("src.routers.router_status.get_estimated_wait_time", return_value=10):
        response = client.get("/job-status/mock_job_id")
    
    assert response.status_code == 200
    data = response.json()
    assert data["job_id"] == "mock_job_id"
    assert data["status"] == "PENDING"
    assert "estimated_wait_time" in data
    assert data["estimated_wait_time"] == 10


def test_get_job_status_active(mock_celery_task):
    """Test that an active job status is returned correctly."""
    _, mock_task = mock_celery_task
    mock_task.return_value.status = "STARTED"

    response = client.get("/job-status/mock_job_id")
    assert response.status_code == 200
    data = response.json()
    assert data["job_id"] == "mock_job_id"
    assert data["status"] == "STARTED"


def test_get_job_status_success(mock_celery_task):
    """Test that a completed job returns the correct result."""
    _, mock_task = mock_celery_task
    mock_task.return_value.status = "SUCCESS"
    mock_task.return_value.ready.return_value = True
    mock_task.return_value.successful.return_value = True
    mock_task.return_value.get.return_value = {"result": "Analysis complete"}

    response = client.get("/job-status/mock_job_id")
    assert response.status_code == 200
    data = response.json()
    assert data["job_id"] == "mock_job_id"
    assert data["status"] == "SUCCESS"
    assert "result" in data
    assert data["result"] == {"result": "Analysis complete"}


def test_get_job_status_failure(mock_celery_task):
    """Test that a failed job returns an appropriate error message."""
    _, mock_task = mock_celery_task
    mock_task.return_value.status = "FAILURE"
    mock_task.return_value.ready.return_value = True
    mock_task.return_value.failed.return_value = True
    mock_task.return_value.result = Exception("Processing error")

    response = client.get("/job-status/mock_job_id")
    assert response.status_code == 200
    data = response.json()
    assert data["job_id"] == "mock_job_id"
    assert data["status"] == "FAILURE"
    assert "error" in data
    assert "Processing error" in data["error"]


def test_get_job_status_invalid_id():
    """Test that an invalid job ID returns an appropriate error message."""
    response = client.get("/job-status/invalid_job_id")
    assert response.status_code == 200
    data = response.json()
    assert data["job_id"] == "invalid_job_id"
    assert data["status"] == "PENDING"  # Default Celery behavior for unknown IDs
