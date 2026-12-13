<p align="center">
  <img src="https://img.shields.io/badge/BriefReady-Scope%20Intelligence%20Platform-3B82F6?style=for-the-badge&logo=lightning&logoColor=white" alt="BriefReady">
  <img src="https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" alt="Streamlit">
  <img src="https://img.shields.io/badge/Gemini%20Flash-8E75F2?style=for-the-badge&logo=google&logoColor=white" alt="Gemini Flash">
  <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/License-MIT-green?style=for-the-badge" alt="MIT License">
  <img src="https://img.shields.io/badge/Tests-Passing-brightgreen?style=for-the-badge" alt="Tests Passing">
</p>

<p align="center">
  <strong>Transform vague client conversations into structured scope intelligence — from raw messages to verified requirements, risk flags, cost estimates & actionable briefs.</strong>
</p>

---

## ✨ Core Features

| Feature | Description |
|---------|-------------|
| 🎯 **Three-Tier Analysis** | Confirmed (verbatim quotes) / Ambiguous (risk explanations) / Missing (impact assessment) |
| 📊 **Deterministic Scoring** | 5-pillar rubric (Timeline 20%, Deliverables 25%, Features 25%, Responsibilities 15%, Constraints 15%) |
| 🚩 **Risk Engine** | 10 automated detectors + contradiction detection (Speed vs Quality, Budget vs Features, Simple vs Complex) |
| 💰 **Cost & Timeline Estimator** | Complexity-based: tiers, phases, team composition, USD/INR ranges |
| 🔮 **Scope Drift Simulator** | What-If analysis: type scope change → instant impact on timeline, cost, team, risks + change order template |
| 🔗 **Client Portal** | Shareable read-only link + auto-generated questionnaire for client sign-off |
| 📄 **Professional Exports** | Markdown, Plain Text, **Professional PDF**, JSON, Clipboard |
| 🌐 **Multilanguage Support** | Auto-detects English, Hindi (Devanagari), Hinglish (Romanized) |
| 🛡️ **Anti-Assumption Guardrails** | Never presents assumptions as facts; every confirmed item has verbatim evidence |

---

## 🏗️ Architecture

```text
User
 ↓
Streamlit UI (Modern SaaS Theme + Animations + 12 Tabs)
 ↓
Gemini Analysis Engine (Gemini Flash + Structured JSON via google-genai SDK)
 ↓
Requirement Classifier (Confirmed / Ambiguous / Missing + Verbatim Evidence)
 ↓
Deterministic Scoring Engine (5-Pillar Rubric + Suggestions)
 ↓
Risk Engine (10 Detectors + Contradiction Detection)
 ↓
Cost & Timeline Estimator (Complexity-Based)
 ↓
Scope Drift Simulator (What-If Analysis)
 ↓
Client Portal (Shareable Read-Only View + Questionnaire)
 ↓
Brief Generator (Markdown + Plain Text + PDF)
 ↓
Output Dashboard (Interactive Tabs + Clipboard / MD / TXT / PDF Export)
```

---

## 🚀 Live Demo

**Try it in 3 steps:**
1. **Paste** a raw client message (email, WhatsApp, Slack, meeting notes)
2. **Click "Analyze"** → Watch the 5-step AI pipeline (Extract → Score → Estimate → Risk → Brief)
3. **Explore 12 tabs** → Original Message → Confirmed → Ambiguous → Missing → Questions → Deliverables → Brief → Client Q&A → Risk Flags → Cost & Timeline → **Scope Drift Simulator** → **Client Portal**

---

## 📦 Quick Start

### Prerequisites
- Python 3.10+
- Gemini API Key ([Get one free](https://aistudio.google.com/apikey))

### Local Setup
```bash
# 1. Clone & enter
git clone https://github.com/your-username/briefready.git
cd briefready

# 2. Virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure API key
cp .env.example .env
# Edit .env → GEMINI_API_KEY=your_key_here

# 5. Run
streamlit run app.py
```

**Opens at:** http://localhost:8501

### Run Tests
```bash
python -m pytest tests/ -v
# 11 tests covering scoring engine & brief builder
```

---

## ☁️ Deploy to Streamlit Cloud (2 Minutes)

1. Push to **public GitHub repo**
2. Go to [share.streamlit.io](https://share.streamlit.io) → **New app**
3. Select repo, branch (`main`), file (`app.py`)
4. **Advanced settings → Secrets** → Add:
   ```toml
   GEMINI_API_KEY = "your_actual_key"
   ```
4. **Deploy** → Live in ~60 seconds

---

## 📁 Project Structure

```
briefready/
├── .streamlit/
│   └── config.toml              # Streamlit theme config
├── core/
│   ├── __init__.py
│   ├── analyzer.py              # Gemini Flash + cache + risk + cost + scope drift + client portal
│   ├── brief_builder.py         # Markdown/PDF/TXT/JSON generation
│   ├── samples.py               # 5 demo samples
│   └── scoring.py               # Deterministic 5-pillar scoring
├── tests/
│   └── test_core.py             # 11 unit tests (all passing)
├── app.py                       # Main Streamlit app (12 tabs, demo flow)
├── requirements.txt
├── .env.example
├── .gitignore
├── version_history.json         # Changelog (sidebar)
├── USER_TESTING.md              # 5 test scenarios
├── CONTRIBUTORS.md
└── README.md
```

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|------------|
| **Frontend** | Streamlit + Custom CSS (Inter font, CSS variables, animations) |
| **AI/ML** | Google Gemini Flash (`google-genai` SDK) + JSON schema enforcement |
| **Scoring** | Pure Python deterministic engine (no AI) |
| **Export** | `fpdf2` (PDF), Markdown, Plain Text, JSON |
| **Cache** | In-memory LRU (50 entries, instant repeat requests) |
| **Tests** | `pytest` (11 unit tests) |

---

## 🔑 Key Innovations

### 1. **Anti-Assumption Guardrails**
> Every "Confirmed" requirement includes a **verbatim quote** from the client's original message. The system **never** invents requirements.

### 2. **Deterministic Scoring (No AI Hallucination)**
5-pillar rubric with transparent math:
- **Complete** = 100% weight
- **Partial** = 50% weight  
- **Missing** = 0% weight
- Weights: Timeline 20% + Deliverables 25% + Features 25% + Responsibilities 15% + Constraints 15% = **100%**

### 3. **Scope Drift Simulator** 🔮
```
Input: "Add mobile app with push notifications"
→ Timeline: +50% | Cost: +50% | Risk: HIGH
→ New team: Mobile Developer
→ Change Order Template (Markdown) ready for client
```

### 4. **Client Portal** 🔗
- Secure, shareable read-only link (30-day expiry)
- Client answers questionnaire inline
- Responses auto-merge back into analysis
- No account required for client

### 5. **Multilanguage Intelligence** 🌐
Auto-detects & processes: **English**, **Hindi (Devanagari)**, **Hinglish (Romanized)**
- Evidence quotes preserved in original script
- Analysis output in English

---

## 🧪 Test Scenarios

| Scenario | Input | Expected |
|----------|-------|----------|
| **Vague Website** | "Modern website ASAP" | 0-39% score, many ambiguous/missing |
| **Partial Mobile App** | Fitness studio with some features | 40-69%, some confirmed, timeline missing |
| **Detailed E-Commerce** | 25 products, payments, specific | 70-100%, mostly confirmed |
| **Contradictory** | "ASAP but no rush" | Contradiction flagged |
| **Empty Input** | "" | Validation error |

### Verification Checklist
- [ ] Evidence quotes exactly match original (verbatim)
- [ ] No invented confirmed requirements
- [ ] Correct classification: Confirmed / Ambiguous / Missing
- [ ] 5-category weighting = 100%
- [ ] Readiness labels: 0-39% Not Ready → 90-100% Ready for Review
- [ ] Sample loader works (one-click)
- [ ] Export works (.md, .txt, .pdf, .json, clipboard)
- [ ] API key never exposed in UI
- [ ] .env, venv, cache in .gitignore

---

## 🔒 Security & Privacy

- **Zero persistence**: All processing in session memory; no database
- **API key safety**: Never logged, printed, or exposed in UI
- **Client confidentiality**: Stateless design = no retention of sensitive ideas
- **Input validation**: 10-char minimum; empty blocked before API call

---

## 🛠️ Development

### Customize Scoring
```python
# core/scoring.py
CATEGORY_WEIGHTS = {
    "timeline": ("Timeline Defined", 20),
    "deliverables": ("Deliverables Specified", 25),
    "core_features": ("Core Features Stated", 25),
    "responsibilities": ("Responsibilities & Content Owner", 15),
    "constraints": ("Budget & Technical Constraints", 15),
}
```

### Add Sample Requests
```python
# core/samples.py
SAMPLE_REQUESTS["6. New Type"] = "Your sample text here..."
```

### Modify Brief Sections
```python
# core/brief_builder.py
def build_editable_brief(...):
    # Add/remove/reorder sections
```

---

## 📄 License

MIT License — Free for personal and commercial use.

---

## 🙏 Acknowledgments

- **Google Gemini Flash** for AI analysis
- **Streamlit** for the reactive web framework
- **fpdf2** for professional PDF generation
- All contributors in [`CONTRIBUTORS.md`](CONTRIBUTORS.md)

---

<p align="center">
  <strong>Built for hackathons • Ready for production • Made with ⚡</strong>
</p>

<p align="center">
  <a href="https://github.com/your-username/briefready/issues">Report Bug</a> •
  <a href="https://github.com/your-username/briefready/issues">Request Feature</a> •
  <a href="https://github.com/your-username/briefready/blob/main/CONTRIBUTORS.md">Contributors</a>
</p>