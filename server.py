from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP
from tavily import TavilyClient
import os
import requests
import json
from dice_roller import DiceRoller

load_dotenv()

mcp = FastMCP("mcp-server")
client = TavilyClient(os.getenv("TAVILY_API_KEY"))

@mcp.tool()
def web_search(query: str) -> str:
    """Search the web for information about the given query"""
    search_results = client.get_search_context(query=query)
    return search_results

@mcp.tool()
def roll_dice(notation: str, num_rolls: int = 1) -> str:
    """Roll the dice with the given notation"""
    roller = DiceRoller(notation, num_rolls)
    return str(roller)

@mcp.tool()
def check_holiday(date: str, country_code: str = "US") -> str:
    """Get holiday information for a specific date and country. Date format: YYYY-MM-DD, Country code: US, CA, GB, etc."""
    try:
        year, month, day = date.split("-")
        
        api_key = os.getenv("HOLIDAY_API_KEY")
        url = f"https://holidays.abstractapi.com/v1/?api_key={api_key}&country={country_code}&year={year}&month={month}&day={day}"
        
        response = requests.get(url, timeout=10)
        
        if response.status_code != 200:
            return f"Error: Could not fetch holiday data for {country_code}. Status: {response.status_code}"
        
        holidays = response.json()
        
        # Check if holidays were found
        if holidays and len(holidays) > 0:
            holiday_info = []
            for holiday in holidays:
                info = f"🎉 {holiday.get('name', 'Unknown Holiday')}"
                if 'description' in holiday and holiday['description']:
                    info += f" - {holiday['description']}"
                if 'type' in holiday:
                    info += f" ({holiday['type']})"
                holiday_info.append(info)
            
            return f"Holiday on {date} in {country_code}:\n" + "\n".join(holiday_info)
        else:
            return f"No holiday found on {date} in {country_code}."
                
    except Exception as e:
        return f"Error: {str(e)}"

if __name__ == "__main__":
    mcp.run(transport="stdio")