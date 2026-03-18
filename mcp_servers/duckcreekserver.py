from mcp.server.fastmcp import FastMCP
import requests
import os

mcp = FastMCP("duckcreek")

DUCK_BASE_URL = os.getenv("DUCK_BASE_URL")
DUCK_TOKEN_URL = os.getenv("DUCK_TOKEN_URL")
CLIENT_ID = os.getenv("DUCK_CLIENT_ID")
CLIENT_SECRET = os.getenv("DUCK_CLIENT_SECRET")

def get_token():
    response = requests.post(
        DUCK_TOKEN_URL,
        data={
            "grant_type": "client_credentials",
            "client_id": CLIENT_ID,
            "client_secret": CLIENT_SECRET,
        },
    )
    return response.json()["access_token"]

@mcp.tool()
def create_quote(data: dict) -> dict:
    """
    Create insurance quote in Duck Creek
    """

    token = get_token()

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }

    response = requests.post(
        f"{DUCK_BASE_URL}/quotes",
        json=data,
        headers=headers,
    )

    return response.json()

if __name__ == "__main__":
    mcp.run()
