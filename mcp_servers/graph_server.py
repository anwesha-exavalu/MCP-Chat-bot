from mcp.server.fastmcp import FastMCP
import pandas as pd
import requests

mcp = FastMCP("graph-server")

QUICKCHART_URL = "https://quickchart.io/chart"


@mcp.tool()
def create_graph(
    data: dict,
    chart_type: str,
    x: str,
    y: str
) -> str:
    """
    Create a graph using QuickChart.

    Parameters:
    - data: dict (column-wise data, e.g. {"Year": [...], "Population": [...]})
    - chart_type: bar | line | pie | scatter
    - x: column name for X-axis
    - y: column name for Y-axis

    Returns:
    - QuickChart image URL
    """

    # Convert incoming data to DataFrame
    df = pd.DataFrame(data)

    if x not in df.columns or y not in df.columns:
        return f"Error: Columns '{x}' or '{y}' not found in data."

    labels = df[x].astype(str).tolist()
    values = df[y].tolist()

    chart_config = {
        "type": chart_type,
        "data": {
            "labels": labels,
            "datasets": [
                {
                    "label": y,
                    "data": values
                }
            ]
        }
    }

    response = requests.post(
        QUICKCHART_URL,
        json={"chart": chart_config}
    )

    return response.url


if __name__ == "__main__":
    mcp.run()
