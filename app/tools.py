from datetime import datetime
from langchain_core.tools import tool


@tool
def get_time() -> str:
    """Get the current date and time."""
    return datetime.now().strftime("%Y-%m-%d %H:%M")