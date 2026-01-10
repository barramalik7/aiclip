# AI Viral Clipper v2.0.0

> **Transform long-form content into viral short-form clips with AI precision**

[![Python 3.12+](https://img.shields.io/badge/Python-3.12+-3776AB?logo=python&logoColor=white)]()
[![Streamlit](https://img.shields.io/badge/Streamlit-1.31+-FF4B4B?logo=streamlit&logoColor=white)]()
[![Gemini](https://img.shields.io/badge/Gemini-3.0_Flash-4285F4?logo=google&logoColor=white)]()

## Features

🧠 **AI-Powered Analysis** — Gemini 3.5 Flash identifies viral segments with "Social Media Strategist" framing

🎨 **10 Caption Styles** — Hormozi, MrBeast, Minimalist, Kinetic, Aesthetic, Raw, Hype, Cinematic, Graphic, Modern TikTok

📱 **Social-Ready Output** — 9:16 format optimized for TikTok, Reels, and Shorts

⚡ **8-Step Processing Engine** — From ingestion to final export, all automated

🎯 **Smart Cropping** — Kalman-filtered face tracking for smooth camera movements
 
 🔧 **Maintainable Architecture** — Decoupled services with Dependency Injection, comprehensive testing, and strict domain boundaries
 
 💎 **Robust Hardware Compatibility** — Automatic CPU fallback for WhisperX transcription handles incompatible/newer CUDA architectures (e.g., RTX 50-series) gracefully using INT8 quantization for maximum memory efficiency.
 
 🛡️ **Data Flow Integrity** — Rigorous connection audit ensures null-safety (Pydantic), exception mapping (domain exceptions), and race condition prevention (lock guards).
 
 🧹 **Repository Hygiene** — Clean `.gitignore` optimized for AI development, guarding against model weight leakage and local IDE artifacts.
 
 🔄 **Optimized Flow** — Style selection now happens at the start, allowing users to define the visual look before processing begins.


## Quick Start

### 1. Clone and Install

```bash
cd aiclip
pip install -r src/requirements.txt
```

### 2. Configure API Key

```bash
cd src
copy .env.example .env
# Edit .env and add your GEMINI_API_KEY
```

### 3. Run the App

```bash
streamlit run app.py
```

Open http://localhost:8501 in your browser.

## 🏗️ System Architecture

The application follows **Clean Architecture** principles, maintaining strict boundaries between layers to ensure maintainability and testability.

```mermaid
graph TD
    P[Presentation Layer: Streamlit] --> A[Application Layer: Services & Pipeline]
    A --> D[Domain Layer: Pure Models]
    A --> I[Infrastructure Layer: Adapters]
    I --> D
```

### Architectural Layers

1. **Presentation Layer** (`src/app.py`, `src/ui/`): Handles the user interface and state management using **Streamlit** with a custom **Glassmorphic** design system.
2. **Application Layer** (`src/services/`): Orchestrated via `VideoService` for high-level business workflows.
3. **Domain Layer** (`src/core/`): Contains the core business logic, **PipelineEngine**, and **Pydantic/SQLModel** entities.
4. **Infrastructure Layer** (`src/adapters/`): Implements external adapters for **Gemini AI**, **WhisperX**, **FFmpeg**, and **yt-dlp**.
5. **Persistence Layer** (`src/db/`): Handles **SQLite** data storage and retrieval.

## The 8-Step Engine

1. **Input & Ingestion** — Validate YouTube URL, fetch metadata
2. **Media Extraction** — Download 1080p video, get transcripts
3. **Viral Analysis** — AI identifies viral segments with scoring
4. **Precision Cutting** — FFmpeg cuts with buffer padding
5. **Visual Reframing** — 9:16 crop with face tracking
6. **Subtitle Generation** — ASS files with style templates
7. **Stylization** — Apply selected caption style
8. **Final Export** — Social-ready output files

## Caption Styles

| Style | Description |
|-------|-------------|
| **Hormozi** | Bold yellow/green caps, word-by-word highlight |
| **Beast** | Energetic primary colors, bouncy Komika font |
| **Minimalist** | Clean Sans Serif, subtle fades, lower-third |
| **Kinetic** | High-speed typography, elastic bouncing |
| **Aesthetic** | Serif fonts, gold/white luxury palette |
| **Raw** | Handwritten/doodle style, authentic feel |
| **Hype** | Ultra-bold red/white, center anchor |
| **Cinematic** | Moody floating text, serif accents |
| **Graphic** | Comic-style bubbles, emoji replacements |
| **Modern TikTok** | Gradient strokes, rounded corners |

## Testing

```bash
pytest tests/ -v
```

## Tech Stack

- **Framework**: Streamlit + ThreadPoolExecutor
- **AI curation**: Gemini 3.5 Flash
- **Transcription**: WhisperX (Large v3) with Phoneme Alignment
- **Media**: FFmpeg, MediaPipe, pysubs2
- **Data**: SQLModel + SQLite
- **Validation**: Pydantic V2
- **Environment**: Python 3.12+

## License

MIT
