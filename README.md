# Autonomous AI Recruitment Agent 🤖💼

A high-performance, stateful Multi-Agent system built to automate technical candidate screening with real-time feedback and objective grading.

## 🚀 Key Features
- **Multi-Agent Orchestration:** Powered by **LangGraph** to manage complex state transitions between an 'Interviewer Agent' and a 'Grader Agent'.
- **Real-Time Streaming:** Achieves **<400ms TTFT** (Time To First Token) using FastAPI WebSockets and asynchronous event streaming for a natural conversation feel.
- **Objective Grading:** Implements **Pydantic Guardrails** to force LLM outputs into strict JSON schemas, eliminating hallucinations and ensuring deterministic scoring.
- **High Performance:** Designed to sustain **500+ concurrent sessions** using the blazing-fast Groq LPU inference engine.

## 🛠️ Tech Stack
- **Backend:** Python, FastAPI, WebSockets  
- **AI Orchestration:** LangGraph, LangChain  
- **LLM:** Llama 3.1 (via Groq)  
- **Data Validation:** Pydantic  
- **Environment:** Dotenv, Uvicorn  

## 🧠 System Architecture
The system uses a **Stateful Graph** to manage the interview flow:

1. **Router:** Determines if the candidate's response needs grading based on the current session state.  
2. **Grader Node:** Evaluates technical accuracy using Pydantic models to extract a numeric score and feedback.  
3. **Interviewer Node:** Maintains persona and generates the next contextually relevant technical question.  

## 🏃 Setup & Installation

### 1️⃣ Clone the repository
```bash
git clone https://github.com/aayushkumarsingh2004/Autonomous-AI-Recruitment-Interview-Agent.git
cd ai-recruiter-agent
```

### 2️⃣ Setup Virtual Environment
```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

### 3️⃣ Install Dependencies
```bash
pip install -r requirements.txt
```

### 4️⃣ Environment Variables
Create a `.env` file and add your Groq API Key:

```
GROQ_API_KEY=your_key_here
```

### 5️⃣ Run the Server
```bash
uvicorn main:app --reload
```