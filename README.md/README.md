# 📰 AI-Powered Article Summarizer & Recommender

A full-stack web application that uses an AI agent to summarize any public article URL and recommend related content using Wikipedia.

---

## 🏗️ Architecture Overview

```
┌─────────────────┐     HTTP POST /summarize      ┌─────────────────────────────────┐
│                 │ ───────────────────────────▶  │        FastAPI Backend          │
│ React Frontend  │                               │                                 │
│  (Port 3000)    │ ◀─────────────────────────── │  scraper.py → agent.py          │
└─────────────────┘  title, summary, keywords,    │       ↓                         │
                     related_articles             │  Wikipedia API (related)        │
                                                  └─────────────────────────────────┘
```

### Components

| Component | Technology | Purpose |
|-----------|-----------|---------|
| Frontend | React | User interface — paste URL, display results |
| Backend | Python FastAPI | API server — orchestrates the agent pipeline |
| Scraper | BeautifulSoup + requests | Fetches and cleans article text from any URL |
| AI Agent | Custom NLP (extractive) | Summarizes text and extracts keywords |
| Recommender | Wikipedia REST API | Finds related articles based on keywords |

---

## ⚙️ Setup & Installation

### Prerequisites
- Python 3.8+
- Node.js 16+
- Git

### 1. Clone the Repository
```bash
git clone https://github.com/YOUR_USERNAME/article-summarizer.git
cd article-summarizer
```

### 2. Backend Setup
```bash
cd backend
python -m venv venv

# Windows
venv\Scripts\activate
# Mac/Linux
source venv/bin/activate

pip install fastapi uvicorn requests beautifulsoup4 httpx
```

### 3. Frontend Setup
```bash
cd ../frontend
npm install
```

---

## ▶️ Running the Application

You need **two terminals** running simultaneously.

**Terminal 1 — Start Backend:**
```bash
cd backend
venv\Scripts\activate
uvicorn main:app --reload --port 8000
```
Backend runs at: `http://localhost:8000`

**Terminal 2 — Start Frontend:**
```bash
cd frontend
npm start
```
Frontend runs at: `http://localhost:3000`

---

## 🧪 Testing the Application

1. Open browser at `http://localhost:3000`
2. Paste any public article URL, for example:
   - `https://en.wikipedia.org/wiki/Artificial_intelligence`
   - `https://en.wikipedia.org/wiki/Machine_learning`
   - `https://en.wikipedia.org/wiki/Climate_change`
3. Click **Summarize →**
4. You will see:
   - Article title
   - 4-sentence extractive summary
   - 6 key topic keywords
   - Related Wikipedia articles

**Test the backend directly:**
```
GET  http://localhost:8000/            → Health check
POST http://localhost:8000/summarize   → Main endpoint
```

---

## 🤖 AI Agent Design

The AI agent is implemented without any paid LLM API, using two techniques:

### Extractive Summarization
1. Split article text into individual sentences
2. Build a word frequency table (excluding stop words)
3. Score each sentence by the sum of its words' frequencies
4. Select the top 4 highest-scoring sentences
5. Return them in original order for coherence

### Keyword Extraction
1. Tokenize all words (5+ characters, alphabetic only)
2. Filter out stop words and Wikipedia noise words
3. Rank by frequency using Python's Counter
4. Return top 6 most frequent meaningful words

### Why Extractive vs Abstractive?
- No paid API required
- Sentences are always grammatically correct
- Deterministic, fast, and easy to maintain

---

## 🔌 API Reference

### POST /summarize
**Request:**
```json
{ "url": "https://en.wikipedia.org/wiki/Machine_learning" }
```
**Response:**
```json
{
  "title": "Machine learning",
  "summary": "Machine learning (ML) is a field of study...",
  "keywords": ["learning", "machine", "training", "model", "neural", "algorithm"],
  "related_articles": [
    {
      "title": "Deep learning",
      "url": "https://en.wikipedia.org/wiki/Deep_learning",
      "summary": "Deep learning is part of a broader family..."
    }
  ]
}
```

---

## 🎨 Design Choices & Trade-offs

| Decision | Choice Made | Trade-off |
|----------|------------|-----------|
| Summarization | Extractive (frequency-based) | No paid API needed, but less fluent than LLM output |
| Related content | Wikipedia API | Free and reliable, but limited to Wikipedia topics |
| No database | In-memory only | Simpler setup, results not cached between requests |
| Article scraping | BeautifulSoup | Works on most sites, blocked by some paywalled sites |

---

## 🚀 Potential Improvements & Scalability

### Integrating a Real LLM
Replace `run_agent()` in `agent.py`:
```python
import anthropic
client = anthropic.Anthropic(api_key="YOUR_KEY")
response = client.messages.create(
    model="claude-opus-4-6",
    max_tokens=500,
    messages=[{"role": "user", "content": f"Summarize in 4 sentences:\n\n{text}"}]
)
summary = response.content[0].text
```

### Scalability Considerations
- **Caching:** Redis to cache summaries by URL
- **Queue:** Celery + RabbitMQ for async scraping jobs
- **Database:** PostgreSQL to store article history
- **Rate Limiting:** Per-IP limits to prevent abuse
- **Containers:** Docker + Kubernetes for horizontal scaling
- **CDN:** Vercel/Cloudflare for frontend delivery

---

## 📁 Project Structure

```
article-summarizer/
├── backend/
│   ├── main.py             # FastAPI app, endpoints, Wikipedia search
│   ├── scraper.py          # URL fetcher and HTML parser
│   └── agent.py            # Summarization and keyword extraction
├── frontend/
│   └── src/
│       └── App.js          # Complete React UI
├── questions/
│   ├── q1_monitoring_agent/    # Q1: API Monitoring Agent (code)
│   ├── q5_task_planner.py      # Q5: Task Planning Agent (code)
│   ├── q6_websocket_logs/      # Q6: Real-time Log Viewer (code)
│   ├── q8_agent_api.py         # Q8: Agent Config Microservice (code)
│   └── written_answers.md      # Q2, Q3, Q4, Q7, Q9 written answers
└── README.md
```

---

## 👩‍💻 Author
Abinaya G — Full Stack SDE AI (Agentic Engineering) Assignment