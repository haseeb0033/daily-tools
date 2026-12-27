"""Unit 2 Gradio web UI + HTTP MCP tools (deploy with free CPU Space)."""
import gradio as gr
import os
from analysis_core import sentiment, keywords, textblob_baseline

def analyze_feedback(text: str) -> dict:
    """Analyze English feedback with transparent evidence and an abstention label."""
    return sentiment(text)

def compare_baseline(text: str) -> dict:
    """Compare course TextBlob baseline with explicit abstention rule."""
    return {"baseline":textblob_baseline(text),"review":sentiment(text)}

def extract_keywords(text: str, limit: int = 5) -> dict:
    """Return up to limit frequent English keywords."""
    return keywords(text, int(limit))

with gr.Blocks(title="Feedback Evidence MCP Lab") as demo:
    gr.Markdown("# Feedback Evidence MCP Lab\nTransparent sentiment and human-review routing. English examples only; no trained model or production accuracy claim. Avoid private inputs.")
    text=gr.Textbox(label="Feedback",lines=4,value="The app is good, but login is broken.")
    with gr.Row():
        analyze=gr.Button("Analyze feedback")
        key=gr.Button("Extract keywords")
        baseline=gr.Button("Compare baseline")
    limit=gr.Slider(1,20,step=1,value=5,label="Keyword count")
    result=gr.JSON(label="Evidence")
    analyze.click(analyze_feedback,inputs=text,outputs=result,api_name="analyze_feedback")
    key.click(extract_keywords,inputs=[text,limit],outputs=result,api_name="extract_keywords")
    baseline.click(compare_baseline,inputs=text,outputs=result,api_name="compare_baseline")
if __name__=="__main__":
    demo.launch(mcp_server=True,server_name="0.0.0.0",server_port=int(os.getenv("PORT","7860")))
