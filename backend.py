import os
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import asyncio
import yfinance as yf
from datetime import datetime
from groq import Groq
from ddgs import DDGS
print("Loading backend.py...")

# Load environment variables
load_dotenv()
groq_api_key = os.getenv("GROQ_API_KEY")

# Validate API keys
if not groq_api_key:
    raise ValueError("GROQ_API_KEY is not set in .env file")

app = FastAPI()

# Add CORS middleware to allow frontend requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Adjust for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class QueryRequest(BaseModel):
    query: str

def fetch_analyst_recommendations(symbol: str = "TSLA"):
    """Fetch analyst recommendations and stock price for a given symbol using yfinance."""
    try:
        stock = yf.Ticker(symbol)
        info = stock.info
        recommendations = stock.recommendations_summary

        # Current stock price
        current_price = info.get("currentPrice", "N/A")

        # Summarize recommendations
        if recommendations.empty:
            recommendation_summary = "No analyst recommendations available."
        else:
            summary_counts = recommendations["To Grade"].value_counts()
            total = sum(summary_counts)
            recommendation_summary = "| Rating | Count | Percentage |\n|--------|-------|------------|\n"
            for rating, count in summary_counts.items():
                percentage = (count / total * 100) if total > 0 else 0
                recommendation_summary += f"| {rating} | {count} | {percentage:.1f}% |\n"

            # Add average price target
            price_target = info.get("targetMeanPrice", "N/A")
            recommendation_summary += f"\n**Average Price Target**: ${price_target} (Current: ${current_price})"

        return {
            "current_price": current_price,
            "recommendation_summary": recommendation_summary
        }
    except Exception as e:
        return {"error": f"Failed to fetch analyst recommendations: {str(e)}"}

def fetch_latest_news(query: str = "Tesla", num_stories: int = 5):
    """Fetch recent news articles using DuckDuckGo Search."""
    try:
        with DDGS() as ddgs:
            results = ddgs.news(query, max_results=num_stories)
        
        if not results:
            return "No news articles found."

        news_summary = "| Date | Headline | Source |\n|------|----------|--------|\n"
        for item in results[:num_stories]:
            date = item.get("date", "N/A")
            title = item.get("title", "N/A")
            source = item.get("source", "N/A")
            news_summary += f"| {date} | {title} | {source} |\n"

        return news_summary
    except Exception as e:
        return f"Failed to fetch news: {str(e)}"

def summarize_with_groq(data: str, query: str):
    """Use Groq API to summarize and format the response."""
    try:
        client = Groq(api_key=groq_api_key)
        prompt = f"""
        You are a financial assistant. Given the following data and user query, generate a concise, markdown-formatted summary. Use tables where appropriate, and include only the final results, not internal processing details. Ensure the response is clear and professional.

        **User Query**: {query}

        **Data**:
        {data}

        **Instructions**:
        - For analyst recommendations, include a table with ratings, counts, and percentages, plus the average price target and current price.
        - For news, include a table with dates, headlines, and sources.
        - Provide a brief narrative summary for each section.
        - Use markdown headers and tables.
        - Cite sources if provided in the data.
        """
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {"role": "system", "content": "You are a helpful financial assistant."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=1000,
            temperature=0.7,
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Error summarizing with Groq: {str(e)}"

def create_response(query: str):
    """Create a markdown-formatted response for the query using Groq API."""
    try:
        response_data = f"# Response to: {query}\n\n"

        if "analyst recommendation" in query.lower():
            data = fetch_analyst_recommendations("TSLA")
            if "error" in data:
                response_data += f"## Analyst Recommendations\n{data['error']}\n"
            else:
                response_data += f"## Current Stock Price\n${data['current_price']}\n\n"
                response_data += f"## Analyst Recommendations\n{data['recommendation_summary']}\n"

        if "latest news" in query.lower():
            news = fetch_latest_news("Tesla", num_stories=5)
            response_data += f"## Latest News\n{news}\n"

        summarized_response = summarize_with_groq(response_data, query)
        return summarized_response
    except Exception as e:
        return f"Error processing query: {str(e)}"

@app.post("/query")
async def handle_query(request: QueryRequest):
    query = request.query
    if not query:
        raise HTTPException(status_code=400, detail="Query cannot be empty")

    async def generate_response():
        try:
            response_text = create_response(query)
            if not response_text:
                yield "No response generated."
                return

            for i in range(0, len(response_text), 100):
                yield response_text[i:i+100]
                await asyncio.sleep(0.1)
        except Exception as e:
            yield f"Error: {str(e)}"

    return StreamingResponse(generate_response(), media_type="text/plain")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
