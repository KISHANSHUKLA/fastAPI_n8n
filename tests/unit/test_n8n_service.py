import pytest
from unittest.mock import patch, MagicMock
from app.services.n8n_service import N8nService

def test_trigger_workflow_success():
    with patch("requests.post") as mock_post:
        # Arrange
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_post.return_value = mock_response
        
        service = N8nService()
        
        # Act
        result = service.trigger_workflow("test-flow", {"key": "value"})
        
        # Assert
        assert result is True
        mock_post.assert_called_once()
        args, kwargs = mock_post.call_args
        assert "test-flow" in args[0]
        assert kwargs["json"] == {"key": "value"}

def test_trigger_workflow_failure_404():
    with patch("requests.post") as mock_post:
        # Arrange
        mock_response = MagicMock()
        mock_response.status_code = 404
        mock_response.text = "Not Found"
        mock_post.return_value = mock_response
        
        service = N8nService()
        
        # Act
        result = service.trigger_workflow("test-flow", {})
        
        # Assert
        assert result is False

def test_trigger_workflow_exception():
    with patch("requests.post") as mock_post:
        # Arrange
        import requests
        mock_post.side_effect = requests.exceptions.RequestException("Connection error")
        
        service = N8nService()
        
        # Act
        result = service.trigger_workflow("test-flow", {})
        
        # Assert
        assert result is False

