
<div align="center">

<img src="https://capsule-render.vercel.app/api?type=venom&height=250&text=LUMORA%20AI&fontSize=75&fontColor=ffffff&stroke=8B5CF6&strokeWidth=2&animation=fadeIn&desc=LESS%20WATCHING.%20MORE%20UNDERSTANDING.&descSize=18&descAlignY=70&color=0:090014,50:241044,100:090014" width="100%"/>

<br/>

### ✦ Turn Videos Into Knowledge

**An AI-powered YouTube video intelligence platform.**

Transform videos into searchable transcripts, intelligent summaries,
actionable insights, and context-aware conversations.

<br/>

<a href="https://github.com/RAUNAK-RAJ19/Lumora">
<img src="https://img.shields.io/badge/PROJECT-LUMORA-8B5CF6?style=for-the-badge&logo=sparkles&logoColor=white"/>
</a>
<img src="https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white"/>
<img src="https://img.shields.io/badge/FastAPI-Backend-009688?style=for-the-badge&logo=fastapi&logoColor=white"/>
<img src="https://img.shields.io/badge/Groq-LLM-F55036?style=for-the-badge"/>
<img src="https://img.shields.io/badge/Whisper-STT-412991?style=for-the-badge"/>

<br/><br/>

[Features](#-features) •
[Architecture](#-system-architecture) •
[Tech Stack](#-technology-stack) •
[Installation](#-getting-started) •
[API](#-api-reference)

<br/>

<img src="https://img.shields.io/github/stars/RAUNAK-RAJ19/Lumora?style=social"/>
<img src="https://img.shields.io/github/forks/RAUNAK-RAJ19/Lumora?style=social"/>
<img src="https://img.shields.io/github/last-commit/RAUNAK-RAJ19/Lumora?color=8B5CF6"/>
<img src="https://img.shields.io/github/license/RAUNAK-RAJ19/Lumora?color=blue"/>

</div>

---

## ✨ About LUMORA

> **Less watching. More understanding.**

LUMORA is an AI-powered video intelligence platform that converts lengthy YouTube videos and local media into structured, searchable knowledge.

Instead of watching an entire video to find one important detail, LUMORA extracts the information that matters and lets you interact with it.

### What makes LUMORA different?

| Capability | What it does |
|:---|:---|
| 🎧 Audio Processing | Extracts and prepares audio from YouTube and local media |
| 📝 Smart Transcription | Converts speech into searchable text |
| 🧠 AI Summarization | Generates intelligent summaries and key insights |
| 🔍 Transcript Search | Retrieves relevant information from video content |
| 💬 AI Video Chat | Answers questions grounded in the transcript |
| 🌐 Multilingual STT | Supports English, Hindi and Hinglish workflows |

---

## 🚀 Features

<table>
<tr>
<td width="50%">

### 🎧 Intelligent Transcription

- YouTube audio extraction
- Local audio/video processing
- Whisper speech recognition
- Sarvam AI transcription
- Audio conversion and chunking

</td>
<td width="50%">

### 🧠 AI-Powered Insights

- Automatic video titles
- Executive summaries
- Key topics and takeaways
- Action items extraction
- Decisions and open questions

</td>
</tr>
<tr>
<td width="50%">

### 💬 Context-Aware AI Chat

- Ask questions about videos
- Transcript-grounded responses
- Relevant context retrieval
- RAG-based question answering

</td>
<td width="50%">

### 🌍 Multilingual Processing

- English transcription
- Hindi / Hinglish translation
- Sarvam API integration
- Whisper fallback mechanism

</td>
</tr>
</table>

---

## 🏗️ System Architecture

LUMORA follows a modular architecture that connects media extraction, speech recognition, LLM-based analysis, and transcript retrieval.

```mermaid
flowchart TB
    A["🎬 YouTube URL / Local Media"]
    B["⚙️ Media Extraction"]
    C["FFmpeg Audio Processing"]
    D{"Language Selection"}

    E["Whisper STT"]
    F["Sarvam AI STT"]

    G["📝 Generated Transcript"]
    H["Groq GPT-OSS-120B"]

    I["📊 AI Insights"]
    J["🔎 Transcript Retriever"]
    K["💬 Video-Grounded Chat"]

    L["🌐 FastAPI Backend"]
    M["🖥️ LUMORA Web Workspace"]

    A --> B --> C --> D
    D -->|English| E
    D -->|Hindi / Hinglish| F
    F -. Fallback .-> E

    E --> G
    F --> G

    G --> H
    G --> J

    H --> I
    H --> K
    J --> K

    I --> L
    K --> L
    L --> M

    style A fill:#312e81,color:#fff,stroke:#818cf8
    style G fill:#164e63,color:#fff,stroke:#22d3ee
    style H fill:#7c2d12,color:#fff,stroke:#fb923c
    style I fill:#14532d,color:#fff,stroke:#4ade80
    style K fill:#581c87,color:#fff,stroke:#c084fc
    style M fill:#1e1b4b,color:#fff,stroke:#a78bfa
```

### 🔄 Processing Pipeline

```mermaid
flowchart LR
    A["Input"] --> B["Extract Audio"]
    B --> C["Convert & Chunk"]
    C --> D["Transcribe"]
    D --> E["Generate Insights"]
    E --> F["Build Retrieval Index"]
    F --> G["AI Chat"]

    style A fill:#312e81,color:#fff
    style D fill:#164e63,color:#fff
    style E fill:#7c2d12,color:#fff
    style F fill:#14532d,color:#fff
    style G fill:#581c87,color:#fff
```

---

## 🧠 Retrieval-Augmented Generation (RAG)

LUMORA uses transcript-based retrieval to answer questions about video content.

### How RAG works

```mermaid
flowchart TD
    A["Generated Transcript"] --> B["Text Chunking"]
    B --> C["TF-IDF Retrieval"]
    C --> D{"Retrieval Available?"}

    D -->|Yes| E["Relevant Context"]
    D -->|No| F["Chroma Fallback"]

    F --> E
    E --> G["Groq LLM"]
    H["User Question"] --> G
    G --> I["Context-Aware Answer"]

    style A fill:#164e63,color:#fff
    style G fill:#7c2d12,color:#fff
    style I fill:#14532d,color:#fff
```

**Retrieval capabilities:**

- Transcript-based context retrieval.
- TF-IDF-based relevance matching.
- In-memory vector retrieval.
- Chroma fallback.
- Context-aware question answering.

---

## 🛠️ Technology Stack

<div align="center">

### Backend & API

<img src="https://skillicons.dev/icons?i=python,fastapi"/>

### AI & Machine Learning

<img src="https://skillicons.dev/icons?i=pytorch"/>

### Frontend

<img src="https://skillicons.dev/icons?i=html,css,js"/>

</div>

| Layer | Technologies |
|:---|:---|
| Language | Python |
| Backend | FastAPI |
| Frontend | HTML, CSS, JavaScript |
| LLM | Groq – `openai/gpt-oss-120b` |
| Speech Recognition | OpenAI Whisper |
| Multilingual STT | Sarvam AI |
| Audio Processing | FFmpeg |
| Media Download | yt-dlp |
| Retrieval | TF-IDF, in-memory vectors, Chroma |
| Environment | Python venv, dotenv |

---

## 🌐 Transcription Engine

LUMORA provides two transcription workflows.

| Feature | English | Hindi / Hinglish |
|:---|:---|:---|
| Engine | Whisper | Sarvam AI |
| Processing | Local | API-based |
| API Key | Not required | Required |
| Fallback | — | Whisper translation |

**Configuration:**

```dotenv
# Groq LLM
GROQ_API_KEY=your_groq_api_key

# Optional multilingual transcription
SARVAM_API_KEY=your_sarvam_api_key

# Whisper model
WHISPER_MODEL=base
```

If Sarvam is unavailable or its API request fails, LUMORA falls back to Whisper translation.

---

## ⚡ Getting Started

Follow these steps to run LUMORA locally.

### 1. Clone the repository

```bash
git clone https://github.com/RAUNAK-RAJ19/Lumora.git

cd Lumora
```

### 2. Create a virtual environment

**Windows PowerShell**

```powershell
python -m venv .venv

.\\.venv\Scripts\Activate.ps1
```

Alternatively:

```powershell
.\\.venv\Scripts\python.exe -m pip install -r Requirements.txt
```

### 3. Install dependencies

```bash
pip install -r Requirements.txt
```

### 4. Install FFmpeg

Download FFmpeg:

https://ffmpeg.org/download.html

Verify installation:

```bash
ffmpeg -version
```

Make sure FFmpeg is available in your system PATH.

### 5. Configure environment variables

Create a `.env` file in the root directory.

```dotenv
GROQ_API_KEY=your_groq_api_key
SARVAM_API_KEY=your_sarvam_api_key
WHISPER_MODEL=base
```

Keep your API keys private. Never commit `.env` to GitHub.

### 6. Launch LUMORA

```powershell
.\\.venv\Scripts\python.exe server.py
```

### 7. Open the application

```text
http://localhost:8000
```

Paste your YouTube URL, select the transcription language, and click **Analyze Video**.

### API Documentation

```text
http://localhost:8000/docs
```

---

## 🔌 API Reference

LUMORA exposes REST API endpoints through FastAPI.

| Method | Endpoint | Description |
|:---|:---|:---|
| GET | `/api/status` | Backend and RAG status |
| POST | `/api/metadata` | Fetch video metadata |
| POST | `/api/process` | Process and analyze media |
| POST | `/api/chat` | Ask questions about transcript |

### Example: Process a YouTube Video

**POST** `/api/process`

```json
{
  "source": "https://www.youtube.com/watch?v=VIDEO_ID",
  "language": "english"
}
```

Supported language values:

- `english`
- `hinglish`

### Example: Ask a Question

**POST** `/api/chat`

```json
{
  "question": "What are the main points discussed in this video?"
}
```

---

## 📂 Project Structure

```text
LUMORA/
│
├── core/
│   ├── extractor.py
│   ├── rag_engine.py
│   ├── summarize.py
│   ├── summarizer.py
│   ├── transcriber.py
│   └── vector_store.py
│
├── static/
│   ├── app.js
│   ├── index.html
│   └── style.css
│
├── utils/
│   └── audio_processor.py
│
├── downloades/
│   └── generated audio & chunks
│
├── main.py
├── server.py
├── Requirements.txt
├── .env
└── README.md
```

---

## 🔐 Important Notes

- YouTube may restrict downloads or embedded playback for certain videos.
- Downloaded audio and generated chunks are stored in `downloades/`.
- The active transcript and RAG chain are maintained in server memory.
- Restarting the server clears the active in-memory session.
- Groq API usage may incur charges.
- Sarvam transcription requires an API key.
- Never expose API credentials in public repositories.

---

## 🎯 Project Vision

LUMORA aims to make video-based learning and information discovery faster, smarter, and more interactive.

Instead of spending hours searching through lengthy videos, users can extract knowledge, discover important insights, and ask questions directly.

<div align="center">

### ✦ Watch Less. Learn More. Think Better.

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:090014,50:241044,100:090014&height=120&section=footer"/>

**Built with ❤️ by [Raunak Raj](https://github.com/RAUNAK-RAJ19)**

</div>
