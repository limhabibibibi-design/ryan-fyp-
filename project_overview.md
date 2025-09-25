# Final Year Project: AI Avatar Älba"

## 🎯 Project Goal
Alba is an **AI-powered speech-to-speech avatar** for Nanyang Polytechnic (NYP).  
She answers student, parent, and industry questions about the **Diploma in AI & Data Engineering (DADE)**.  

Albamust:
- ✅ Give **factually correct answers** for school queries (from `facts.json`).
- ✅ Stay **friendly and natural** for casual chat.
- ✅ Support **speech-to-speech interaction**.
- ✅ Mimic **lip sync + hand gestures** via a 3D avatar.
- ✅ Be fully **containerised with Docker** for portability.

---

## ⚙️ Technical Setup

- **Environment**: macOS Intel i7, Python 3.13, `.venv`
- **Backend Models** (via Ollama):
  - `phi3:mini` → casual chitchat (fast, warm, 1–2 sentences).
  - `mistral:7b-instruct-q4_0` → school Q&A (fact-grounded).
- **Knowledge Base**:
  - `facts.json` (merged admissions, careers, opportunities, facilities).
  - Always the **single source of truth** for school answers.
- **RAG**: FAISS index (`rag_adapter.py`) for official site evidence.
- **Intent Routing**:
  - Keyword + alias detection for **school vs casual**.
  - Supports **split intent** (e.g., “How are you, and how long is the diploma?”).
- **Frontend**:
  - CLI (`chat_cli_rag.py`) and FastAPI server (`server.py`).
  - Planned web UI with voice + avatar.

---

## ✅ Current State

- Stable **text Q&A** with fact-first answers.  
- **Split intent routing** works (handles mixed casual + school queries).  
- **Failsafe fallback** for unknown queries (suggests rephrasing / contacting coordinator).  
- QA checklist verifies correctness for requirements, duration, modules, careers, universities, overseas, and facilities.  

---

## 🚀 End Goal

By the end of the project, Aria will:
1. Answer **factual school questions** with no hallucinations.
2. Handle **casual small talk** warmly and naturally.
3. Support **speech input (STT)** and **speech output (TTS)**.
4. Animate a **3D web avatar** with lip sync + simple gestures.
5. Be packaged into **Docker** for seamless deployment.

---

## 📊 Roadmap

![AI Avatar Roadmap](gantt_chart.png)

### Timeline
- **Sep 1 – Sep 10**: Stabilize text Q&A ✅
- **Sep 12 – Sep 18**: Containerize with Docker
- **Sep 19 – Sep 24**: Add Speech-to-Text (STT)
- **Sep 25 – Sep 30**: Add Text-to-Speech (TTS)
- **Oct 1 – Oct 4**: Integrate STT + TTS
- **Oct 5 – Oct 15**: Build 3D Avatar (lip sync + gestures)
- **Oct 16 – Oct 22**: Integrate Avatar with backend
- **Oct 23 – Oct 28**: Polish: Logging, Analytics, UI
- **Oct 29 – Oct 31**: Final Deployment & Showcase
