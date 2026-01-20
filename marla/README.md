# Marla - Conversational AI for Midway Bluffs Friends

A voice and text conversational interface with dual-format logging infrastructure, built to support Midway Bluffs Friends' community advocacy work around Arkansas lake access rights.

**Created by:** Aimé Ontario Fraser (AI Experience Architect)
**Client:** Allison, Midway Bluffs Friends
**Purpose:** Real client work + portfolio piece demonstrating THoB methodology

---

## What This Is

Marla is a **test project proving the approach works** - a conversational AI assistant that:
- Accepts voice OR text input from users
- Processes questions through Claude or GPT (configurable)
- Responds via voice OR text output
- **Logs everything in dual format** (human-readable transcripts + CSV data)

This is foundational infrastructure for building conversational AI systems that enable meaningful analysis of conversation quality, not just metrics.

---

## Why It Matters: The Logging Foundation

Current AI evaluation approaches give numbers ("58% improvement") without insight into WHAT improved or WHY. This system is built on a different principle:

**"Instrumented systems that enable meaningful analysis"**

### Dual-Format Logging

**1. Human-Readable Markdown Transcripts** (`logs/transcripts/`)
```markdown
# Conversation with Allison - 2026-01-20 14:23:15
## Turn 1 (14:23:15)
**User:** How do I access the lake?
**Marla:** Based on Arkansas law...
*Model: claude-3-5-sonnet-20241022 | Tokens: 234 | Latency: 1200ms*
```
- Read conversations naturally
- Search for patterns with grep/text editor
- Manual quality review for low-volume conversations
- Commit to git to track how responses evolve

**2. CSV Exports** (`logs/csv/`)
```csv
timestamp,conversation_id,turn,role,message,tokens_in,tokens_out,latency_ms,model
2026-01-20T14:23:15Z,conv-001,1,user,"How do I...",0,0,0,n/a
2026-01-20T14:23:16Z,conv-001,1,assistant,"Based on...",45,234,1200,claude-3-5-sonnet
```
- Quantitative analysis in Excel/Pandas
- Pivot tables, charts, token cost calculations
- Scalable to thousands of conversations
- Export for further analysis tools

**Both formats, always.** This builds the foundation for a methodology that works from 10 conversations to 10,000.

---

## Architecture: Model-Agnostic Design

One of Marla's key features is **easy switching between Claude and GPT** to test which model serves the rural community audience better.

### Why Model Agnostic?

We don't yet know which model will work better for Midway Bluffs:
- **Claude** might be more rigorous and accurate with legal content
- **GPT** might have a softer tone that's more accessible to community members

The architecture supports testing both and comparing results.

### How It Works

```
┌─────────────────────────────────────────────────────┐
│                    Frontend                          │
│  (HTML/JS - Voice & Text Interface)                 │
└────────────────┬────────────────────────────────────┘
                 │ HTTP/JSON
┌────────────────▼────────────────────────────────────┐
│               Flask API (app.py)                     │
│         Session Management & Routing                 │
└────────┬───────────────────────────────┬────────────┘
         │                               │
         │ Model Abstraction Layer       │
         │ (conversation_engine.py)      │
         │                               │
    ┌────▼──────┐                   ┌───▼───────┐
    │  Claude    │                   │  OpenAI   │
    │  Engine    │                   │  Engine   │
    └────┬──────┘                   └───┬───────┘
         │                               │
         └───────────┬───────────────────┘
                     │
            ┌────────▼──────────┐
            │   Dual Logger     │
            │  (logger.py)      │
            └────────┬──────────┘
                     │
        ┌────────────┴─────────────┐
        │                          │
   ┌────▼─────┐              ┌────▼────┐
   │Markdown  │              │  CSV    │
   │Transcripts│              │  Data   │
   └──────────┘              └─────────┘
```

### File Structure

```
marla/
├── backend/
│   ├── app.py                    # Flask API - routes and session management
│   ├── config.py                 # Model configuration (SWITCH HERE)
│   ├── conversation_engine.py    # Abstract base class
│   ├── claude_engine.py          # Claude implementation
│   ├── openai_engine.py          # OpenAI/GPT implementation
│   ├── logger.py                 # Dual-format logging system
│   └── requirements.txt          # Python dependencies
├── frontend/
│   ├── index.html               # Web interface
│   └── app.js                   # Voice/text handling + API communication
├── logs/
│   ├── transcripts/             # Markdown conversation logs
│   └── csv/                     # CSV data exports
├── .env.example                 # Template for API keys
└── README.md                    # This file
```

---

## Setup Instructions

### Prerequisites

- Python 3.8 or higher
- A modern web browser (Chrome, Firefox, Edge, Safari)
- API keys for Claude and/or GPT

### 1. Get API Keys

**Anthropic (Claude):**
1. Visit https://console.anthropic.com/
2. Sign up or log in
3. Navigate to API Keys section
4. Create a new API key

**OpenAI (GPT):**
1. Visit https://platform.openai.com/api-keys
2. Sign up or log in
3. Create a new API key

### 2. Install Backend Dependencies

```bash
cd marla/backend
pip install -r requirements.txt
```

### 3. Configure API Keys

```bash
# From the marla/ directory
cp .env.example .env

# Edit .env and add your actual API keys
# Use any text editor:
nano .env
```

Your `.env` file should look like:
```
ANTHROPIC_API_KEY=sk-ant-api03-xxxxxxxxxxxx
OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxxxx
```

### 4. Choose Your Model

Edit `backend/config.py` and set the active model:

```python
# Change this line to switch between models
ACTIVE_MODEL = "claude"  # or "openai" for GPT
```

### 5. Start the Backend

```bash
cd backend
python app.py
```

You should see:
```
 * Running on http://0.0.0.0:5000
```

### 6. Open the Frontend

Open `frontend/index.html` in your web browser. You can either:
- Double-click the file
- Right-click → Open With → Browser
- Drag the file into your browser window

---

## Usage

### Text Input
1. Type your message in the input box
2. Click "Send" or press Enter
3. Marla responds with text

### Voice Input
1. Click the "🎤 Voice" button
2. Speak your question (you'll see "Listening...")
3. Marla responds with both text and voice

### Switching Models

To test both Claude and GPT:

1. **Stop the backend** (Ctrl+C in terminal)
2. **Edit** `backend/config.py`:
   ```python
   ACTIVE_MODEL = "openai"  # Changed from "claude"
   ```
3. **Restart the backend**: `python app.py`
4. **Refresh the browser** - the model indicator will update

### Viewing Logs

**Transcripts (for reading):**
```bash
cd logs/transcripts
# Open any .md file in a text editor
```

**CSV Data (for analysis):**
```bash
cd logs/csv
# Open with Excel, Google Sheets, or Python pandas
```

Example Python analysis:
```python
import pandas as pd

# Load today's conversations
df = pd.read_csv('logs/csv/conversations_2026-01-20.csv')

# Filter by model
claude_convos = df[df['model'].str.contains('claude')]
gpt_convos = df[df['model'].str.contains('gpt')]

# Average response time
print(f"Claude avg latency: {claude_convos['latency_ms'].mean()}ms")
print(f"GPT avg latency: {gpt_convos['latency_ms'].mean()}ms")

# Token usage
print(f"Claude tokens: {claude_convos['tokens_out'].sum()}")
print(f"GPT tokens: {gpt_convos['tokens_out'].sum()}")
```

---

## Design Principles (THoB - Trojan Horse of Benevolence)

This system embodies several key principles:

### 1. **Transparency as Respect**
Everything is logged. Nothing is hidden. Both the system and the user benefit from complete visibility into what's happening.

### 2. **Modular Architecture Enables Understanding**
Clean separation between components means:
- You can understand each piece independently
- You can swap implementations without rebuilding everything
- Future collaborators (human or AI) can modify with confidence

### 3. **Building for Dignity at Scale**
The same ethical architecture serves 10 users or 10,000:
- Small-scale respect (Midway Bluffs community)
- Uses identical logging and transparency infrastructure
- Ready to scale when needed

### 4. **Efficiency as Care**
Lightweight, elegant solutions that don't waste resources:
- Simple Python + Flask (not complex frameworks)
- Browser-based frontend (no app store approval needed)
- Files as storage (no database overhead for low volume)
- Respect for both human needs and planetary limits

---

## Technical Choices Explained

### Why Flask instead of FastAPI?
Flask is simpler and more mature. FastAPI adds async capabilities we don't need yet. Keep it simple until complexity is justified.

### Why browser speech API instead of separate voice service?
Zero installation for users. Works immediately. Can be replaced later if needed, but browser APIs are surprisingly capable.

### Why files instead of a database?
For low-volume conversations (Midway Bluffs), files are:
- Easier to read directly
- Simpler to backup (just copy a folder)
- No database server to maintain
- Easy to version control with git

When you scale to hundreds of daily conversations, migrate to PostgreSQL. The logger.py module can be swapped without changing anything else.

### Why both markdown AND CSV?
Different questions need different formats:
- "What did Allison ask yesterday?" → Read the transcript
- "What's our average response time?" → Query the CSV
- "Are GPT responses longer than Claude's?" → Analyze CSV
- "Is this response helpful?" → Read the conversation context

Having both from day one means you learn what each format teaches you.

---

## Next Steps

This is a **foundation**. Here's what can be built on it:

### Immediate (Testing Phase)
- [ ] Add system prompt for Midway Bluffs context
- [ ] Test with real questions from Allison
- [ ] Compare Claude vs GPT responses side-by-side
- [ ] Review transcripts for conversation quality

### Near Term (Deployment)
- [ ] Add user authentication (if needed)
- [ ] Deploy backend to cloud server
- [ ] Add conversation history within sessions
- [ ] Mobile-responsive UI improvements

### Long Term (Scaling)
- [ ] Database migration for higher volume
- [ ] Automated analysis dashboard
- [ ] Multi-turn conversation context
- [ ] Integration with knowledge base / document search

---

## Troubleshooting

**"Failed to connect to server"**
- Is the backend running? Check terminal for errors
- Is it running on port 5000? Look for "Running on http://0.0.0.0:5000"

**"Missing API key" error**
- Check your `.env` file exists in the `marla/` directory
- Verify the API key is correct (no extra spaces)
- Make sure you restarted the backend after adding the key

**Voice input not working**
- Voice recognition requires HTTPS in some browsers
- Try Chrome or Edge (best support for Web Speech API)
- Check microphone permissions in browser settings

**"Invalid session_id" error**
- Refresh the page to start a new session
- Session is stored in memory - restarting backend clears sessions

---

## Contact

Built by Aimé Ontario Fraser as part of the Trojan Horse of Benevolence practice.

For questions about this project or THoB methodology, reach out to Aimé.

---

## License

This is portfolio work + real client project. Code is provided as reference for understanding the architecture and methodology.
