📊 Finance AI Chatbot

An AI-powered finance chatbot that leverages Groq API for intelligent query responses. It can:

Fetch stock data using yfinance.

Retrieve latest financial news using DuckDuckGo.

Summarize results in a conversational format.

🚀 Features

Ask about stocks 📈

Get the latest finance news 📰

Summarized responses with AI ✨

Simple web-based chat UI 💬

⚡ Getting Started
1️⃣ Install dependencies

Open a terminal in your project folder and run:

pip install -r requirements.txt

2️⃣ Get a Groq API Key

Go to Groq
 and sign up (if you don’t have an account).

Generate your API key.

3️⃣ Set up the API Key

Create a .env file in your project folder and add:

GROQ_API_KEY=your_api_key_here


Alternatively, you can set it directly in PowerShell or CMD:

$env:GROQ_API_KEY="your_api_key_here"


✅ To verify:

echo $env:GROQ_API_KEY

4️⃣ Start the Backend

Run the backend service:

python backend.py

5️⃣ Run the Frontend

Open index.html with Live Server (VS Code extension recommended).

Interact with your Finance AI Chatbot in the browser.

🛠️ Tech Stack

Python (FastAPI backend)

Groq API (AI responses)

yfinance (stock data)

DuckDuckGo Search (news fetching)

HTML, CSS, JavaScript (frontend chat UI)

⚠️ Notes

If you see Key not found error → make sure the API key is set in .env or via environment variable.

Use Python 3.9+ for best compatibility.

📌 Example Queries

"Show me the latest price of Tesla"

"What’s the news about Bitcoin today?"

"Summarize Apple stock performance this week"