import os
import httpx
from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

load_dotenv()

OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")
if not OPENWEATHER_API_KEY:
    raise RuntimeError("OPENWEATHER_API_KEY not set")

mcp = FastMCP("weather-mcp")


@mcp.tool()
async def get_weather(city: str) -> str:
    """
    Get current weather for a city using OpenWeatherMap.
    """
    url = "https://api.openweathermap.org/data/2.5/weather"
    params = {
        "q": city,
        "appid": OPENWEATHER_API_KEY,
        "units": "metric",
    }

    async with httpx.AsyncClient(timeout=10) as client:
        resp = await client.get(url, params=params)
        resp.raise_for_status()
        data = resp.json()

    description = data["weather"][0]["description"]
    temp = data["main"]["temp"]
    feels_like = data["main"]["feels_like"]
    humidity = data["main"]["humidity"]

    return (
        f"Weather in {city}:\n"
        f"- Condition: {description}\n"
        f"- Temperature: {temp}°C\n"
        f"- Feels like: {feels_like}°C\n"
        f"- Humidity: {humidity}%"
    )


if __name__ == "__main__":
    # HTTP MCP server
   mcp.run(transport="streamable-http")

