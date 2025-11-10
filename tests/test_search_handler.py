"""Tests for the search_charts handler function."""

import json
from unittest.mock import MagicMock, patch

import pytest

from datawrapper_mcp.handlers.search import search_charts


@pytest.mark.asyncio
@patch("datawrapper_mcp.handlers.search.requests.get")
@patch("datawrapper_mcp.handlers.search.get_api_token")
async def test_search_charts_returns_text_content(mock_get_token, mock_requests_get):
    """Test that search_charts returns a list with one TextContent."""
    # Mock the API token
    mock_get_token.return_value = "test_token"

    # Mock the API response
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "list": [
            {
                "id": "abc123",
                "title": "Test Chart",
                "type": "d3-bars",
                "createdAt": "2024-01-01T00:00:00.000Z",
                "lastModifiedAt": "2024-01-02T00:00:00.000Z",
                "publicUrl": "https://datawrapper.dwcdn.net/abc123/",
            }
        ],
        "total": 1,
    }
    mock_requests_get.return_value = mock_response

    result = await search_charts({"query": "test"})

    assert isinstance(result, list)
    assert len(result) == 1
    assert result[0].type == "text"
    assert isinstance(result[0].text, str)


@pytest.mark.asyncio
@patch("datawrapper_mcp.handlers.search.requests.get")
@patch("datawrapper_mcp.handlers.search.get_api_token")
async def test_search_charts_returns_valid_json(mock_get_token, mock_requests_get):
    """Test that search_charts returns valid JSON."""
    # Mock the API token
    mock_get_token.return_value = "test_token"

    # Mock the API response
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "list": [
            {
                "id": "abc123",
                "title": "Test Chart",
                "type": "d3-bars",
                "createdAt": "2024-01-01T00:00:00.000Z",
                "lastModifiedAt": "2024-01-02T00:00:00.000Z",
                "publicUrl": "https://datawrapper.dwcdn.net/abc123/",
            }
        ],
        "total": 1,
    }
    mock_requests_get.return_value = mock_response

    result = await search_charts({"query": "test"})

    # Should be parseable as JSON
    data = json.loads(result[0].text)
    assert isinstance(data, dict)
    assert "total" in data
    assert "count" in data
    assert "charts" in data


@pytest.mark.asyncio
@patch("datawrapper_mcp.handlers.search.requests.get")
@patch("datawrapper_mcp.handlers.search.get_api_token")
async def test_search_charts_response_structure(mock_get_token, mock_requests_get):
    """Test that response has expected structure."""
    # Mock the API token
    mock_get_token.return_value = "test_token"

    # Mock the API response
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "list": [
            {
                "id": "abc123",
                "title": "Test Chart",
                "type": "d3-bars",
                "createdAt": "2024-01-01T00:00:00.000Z",
                "lastModifiedAt": "2024-01-02T00:00:00.000Z",
                "publicUrl": "https://datawrapper.dwcdn.net/abc123/",
            }
        ],
        "total": 1,
    }
    mock_requests_get.return_value = mock_response

    result = await search_charts({"query": "test", "limit": 10})
    data = json.loads(result[0].text)

    # Check all expected keys are present
    assert "total" in data
    assert "count" in data
    assert "charts" in data

    # Check values
    assert data["total"] == 1
    assert data["count"] == 1
    assert isinstance(data["charts"], list)
    assert len(data["charts"]) == 1

    # Check chart structure
    chart = data["charts"][0]
    assert chart["id"] == "abc123"
    assert chart["title"] == "Test Chart"
    assert chart["type"] == "d3-bars"


@pytest.mark.asyncio
@patch("datawrapper_mcp.handlers.search.requests.get")
@patch("datawrapper_mcp.handlers.search.get_api_token")
async def test_search_charts_no_results(mock_get_token, mock_requests_get):
    """Test search_charts when no results are found."""
    # Mock the API token
    mock_get_token.return_value = "test_token"

    # Mock the API response with empty results
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "list": [],
        "total": 0,
    }
    mock_requests_get.return_value = mock_response

    result = await search_charts({"query": "nonexistent"})

    assert isinstance(result, list)
    assert len(result) == 1
    assert "No charts found" in result[0].text


@pytest.mark.asyncio
@patch("datawrapper_mcp.handlers.search.requests.get")
@patch("datawrapper_mcp.handlers.search.get_api_token")
async def test_search_charts_api_error(mock_get_token, mock_requests_get):
    """Test search_charts when API returns an error."""
    # Mock the API token
    mock_get_token.return_value = "test_token"

    # Mock the API response with error
    mock_response = MagicMock()
    mock_response.status_code = 401
    mock_response.text = "Unauthorized"
    mock_requests_get.return_value = mock_response

    result = await search_charts({"query": "test"})

    assert isinstance(result, list)
    assert len(result) == 1
    assert "Error searching charts" in result[0].text
    assert "401" in result[0].text
