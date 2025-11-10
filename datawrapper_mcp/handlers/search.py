"""Handler for searching Datawrapper charts."""

import json

import requests
from mcp.types import TextContent

from ..utils import get_api_token


async def search_charts(arguments: dict) -> list[TextContent]:
    """Search for charts using the Datawrapper API.

    Args:
        arguments: Dictionary containing:
            - query: Search query string (optional)
            - limit: Maximum number of results to return (optional, default 100)
            - offset: Number of results to skip (optional, default 0)
            - order: Sort order - 'ASC' or 'DESC' (optional, default 'DESC')
            - orderBy: Field to sort by - 'createdAt', 'lastModifiedAt', or 'publishedAt' (optional, default 'lastModifiedAt')

    Returns:
        List of matching charts with their metadata
    """
    api_token = get_api_token()

    # Build query parameters
    params = {}

    # Add search query if provided
    if "query" in arguments and arguments["query"]:
        params["search"] = arguments["query"]

    # Add pagination parameters
    if "limit" in arguments:
        params["limit"] = arguments["limit"]

    if "offset" in arguments:
        params["offset"] = arguments["offset"]

    # Add sorting parameters
    if "order" in arguments:
        params["order"] = arguments["order"]

    if "orderBy" in arguments:
        params["orderBy"] = arguments["orderBy"]

    # Make API request
    headers = {
        "Authorization": f"Bearer {api_token}",
        "Accept": "application/json",
    }

    response = requests.get(
        "https://api.datawrapper.de/v3/charts",
        headers=headers,
        params=params,
    )

    if response.status_code != 200:
        return [
            TextContent(
                type="text",
                text=f"Error searching charts: {response.status_code} - {response.text}",
            )
        ]

    data = response.json()

    # Format the response
    charts = data.get("list", [])
    total = data.get("total", len(charts))

    if not charts:
        return [
            TextContent(
                type="text",
                text="No charts found matching your search criteria.",
            )
        ]

    # Format chart information for display
    chart_summaries = []
    for chart in charts:
        summary = {
            "id": chart.get("id"),
            "title": chart.get("title", "Untitled"),
            "type": chart.get("type"),
            "createdAt": chart.get("createdAt"),
            "lastModifiedAt": chart.get("lastModifiedAt"),
            "publicUrl": chart.get("publicUrl"),
        }
        chart_summaries.append(summary)

    result = {
        "total": total,
        "count": len(charts),
        "charts": chart_summaries,
    }

    return [TextContent(type="text", text=json.dumps(result, indent=2))]
