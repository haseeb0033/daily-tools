"""Unit 2: real MCP stdio server. No API keys or model service needed."""
from mcp.server.fastmcp import FastMCP
from analysis_core import sentiment, keywords, textblob_baseline

mcp = FastMCP("feedback-review")
@mcp.tool()
def analyze_feedback(text: str) -> dict:
    """Analyze English feedback and return evidence; uncertain feedback is marked for human review."""
    return sentiment(text)

@mcp.tool()
def extract_keywords(text: str, limit: int = 5) -> dict:
    """Return frequent English keywords. Limit must be 1-20."""
    return keywords(text,limit)

@mcp.tool()
def compare_baseline(text: str)->dict:
    """Compare TextBlob baseline with evidence-based review rule."""
    return {"baseline":textblob_baseline(text),"review":sentiment(text)}

if __name__ == "__main__":
    mcp.run(transport="stdio")
