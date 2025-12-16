Great 👍
Here is the **updated, final `README.md`**, tailored **exactly** to your repository:

👉 **Repo:** [https://github.com/Naresh-4ai/website_bot](https://github.com/Naresh-4ai/website_bot)

You can **replace your current README** with this.

---

# ☕ ChaiDocs AI – Website Bot

An **AI-powered documentation assistant** that answers questions **only from ChaiCode Docs**, explained in the friendly **Chai aur Code** teaching style.

This project demonstrates an **agentic RAG-style pipeline** built using **LangGraph**, with **strict source control** (no Wikipedia, no W3Schools), wrapped in a clean **Streamlit UI**.

🔗 **Repository:** [https://github.com/Naresh-4ai/website_bot](https://github.com/Naresh-4ai/website_bot)

---

## 🚀 Features

* ✅ Answers sourced **only from ChaiDocs**
* ✅ No hallucinated external links
* ✅ Agent-based pipeline using **LangGraph**
* ✅ Clean Streamlit UI
* ✅ Hinglish explanations (Chai aur Code style ☕)
* ✅ CLI + Web UI support
* ✅ Suitable for college projects & portfolios

---

## 🧠 Project Structure

```
website_bot/
│
├── app.py              # Streamlit UI (frontend)
├── main.py             # LangGraph pipeline & agents (core logic)
├── requirements.txt    # Python dependencies
├── .env                # API keys (user must create)
└── venv/               # Python virtual environment
```

---

## ⚙️ Setup Instructions

### 1️⃣ Clone the Repository

```bash
git clone https://github.com/Naresh-4ai/website_bot.git
cd website_bot
```

---

### 2️⃣ Create & Activate Virtual Environment

#### 🪟 Windows (PowerShell)

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

#### 🐧 macOS / Linux

```bash
python3 -m venv venv
source venv/bin/activate
```

You should see `(venv)` in your terminal.

---

### 3️⃣ Install Dependencies

```bash
pip install -r requirements.txt
```

---

### 4️⃣ Create `.env` File (REQUIRED)

Create a file named **`.env`** in the project root and add:

```env
OPENAI_API_KEY=your_openai_api_key_here
```

⚠️ **Important**

* Do NOT commit `.env` to GitHub
* Keep your API key private

---

## ▶️ Running the Project

### 🔹 Run Streamlit App (Recommended)

```bash
streamlit run app.py
```

Open in browser:

```
http://localhost:8501
```

---

### 🔹 Run CLI Version (Optional)

```bash
python main.py
```

---

## 🧩 How It Works (High-Level)

1. User enters a question
2. Query is expanded into sub-queries
3. Relevant ChaiDocs pages are selected
4. Contextual chunks are inferred
5. Answer is generated
6. **Sources are enforced by code (not the LLM)**
7. Final response is styled in Chai aur Code tone

---

## 🛡️ Source Safety Guarantee

The system **cannot** return links from:

* ❌ Wikipedia
* ❌ W3Schools
* ❌ Random blogs

✅ Only verified **ChaiDocs URLs** are shown.

---

## 📌 Tech Stack

* Python
* OpenAI (GPT-4.1-mini)
* LangGraph
* Streamlit
* Pydantic
* python-dotenv

---

## 🎓 Use Cases

* College mini / major project
* Agentic AI & RAG demonstration
* LangGraph learning reference
* Portfolio-ready AI project

---

## 🧠 Architecture Principle

* **main.py** → 🧠 Brain (agents, logic, RAG rules)
* **app.py** → 😄 Face (UI only)

This prevents logic drift and ensures **consistent answers** across CLI and UI.

---

## ☕ Final Note

Bugs are part of learning.
Consistency beats motivation.
Projects beat certificates.

**Chalo code karte hain 🚀**

