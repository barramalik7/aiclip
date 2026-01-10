# AI Viral Clipper: Professional Roadmap & Architecture

> **Focus:** Performance, Scalability, and Premium UX
> **Architecture:** Modular Clean Architecture (Event-Driven)
> **Status:** ✅ PROJECT COMPLETE — All 8 Milestones Finished

---

## 💎 Project Vision
Build a state-of-the-art AI Video Clipping suite leveraging high-performance local processing (Whisper, FFmpeg) and advanced AI Curation (Gemini) to transform long-form content into viral short-form clips.

## 🏗️ Architecture

```mermaid
graph TD
    UI[Presentation Layer: Streamlit + Custom CSS]
    Service[Application Layer: VideoService & Pipeline]
    Infra[Infrastructure Layer: Adapters & Registry]
    Domain[Domain Layer: Models & Core Logic]
    
    UI --> Service
    Service --> Domain
    Service --> Infra
    Infra --> Domain
```

### Key Improvements:
- **Lightweight DI**: Simple Container classes over complex registries
- **8-Step Processing Engine**: From ingestion to final social-ready export
- **Threaded EventBus**: Background processing keeps UI responsive
- **Strict Domain Mapping**: Pydantic models at all boundaries
- **Premium Design System**: Glassmorphic UI (Zinc/Slate theme)
- **10 Caption Styles**: Hormozi, MrBeast, Minimalist, Kinetic, Aesthetic, Raw, Hype, Cinematic, Graphic, Modern TikTok
- **Social Media Strategist AI**: `gemini-3-flash-preview` with Hook/Trigger analysis

---

## 📁 Folder Structure

```text
src/
├── .env                        # API Keys (GEMINI_API_KEY, etc.)
├── .gitignore                  # Ignore temp/, output/, .venv/
├── app.py                      # Main UI Controller
├── requirements.txt            # Dependency manifest
├── adapters/                   # Infrastructure Layer (Adapters)
│   ├── gemini_adapter.py       # Gemini 3.5 Flash Integration
│   ├── whisperx_adapter.py     # WhisperX Transcription
│   ├── ffmpeg_adapter.py       # FFmpeg Media Handling
│   └── youtube_adapter.py      # yt-dlp Video Ingestion
├── core/                       # Domain Layer (Pure Entities & Engine)
│   ├── engine.py               # 8-Step Pipeline Engine
│   ├── models.py               # Pydantic/SQLModel entities
│   ├── exceptions.py           # Custom Error hierarchy
│   └── styles.py               # 10 Caption Style Templates
├── services/                   # Application Layer (Orchestration)
│   ├── video_service.py        # Video Workflow Singleton
│   ├── curation_service.py     # AI Curation Logic
│   └── data_service.py         # Persistence Orchestration
├── db/                         # Persistence Layer (SQLite)
│   ├── database.py             # SQLModel Session Management
│   └── repository.py           # Data Access Patterns
├── ui/                         # Presentation Layer (View)
│   ├── components/             # Reusable UI widgets
│   └── styles/                 # Custom Glassmorphic CSS
├── shared/                     # Cross-cutting Concerns (Utilities)
│   ├── config/                 # Pydantic Settings
│   ├── logging/                # Structured Logging
│   └── decorators.py           # Error Handlers & Utilities
├── temp/                       # Temporary processing artifacts
└── output/                     # Final render social-ready clips
```

---

## 🗺️ Execution Roadmap (Risk-Ordered)

### ✅ Milestone 1: Media Pipeline Prototyping (COMPLETE)
*Goal: Prove smooth 1080p cutting, face-tracked cropping, and subtitle burning.*
- [x] Initialize project (Python 3.12): `yt-dlp`, `ffmpeg-python`, `openai-whisper`, `mediapipe`, `pysubs2`
- [x] FFmpeg precise cutting and `.ass` subtitle building (10 styles)
- [x] Kalman Filter smoothing for 9:16 crops
- [x] Threaded execution via `ThreadPoolExecutor`

### ✅ Milestone 2: Domain & Persistence (COMPLETE)
*Goal: Establish strict data contracts and history storage.*
- [x] SQLModel schema and Pydantic domain models (Video, ViralClip)
- [x] Database Adapter for SQLite history management
- [x] Centralized Config and Logging

### ✅ Milestone 3: AI Integration (COMPLETE)
*Goal: Advanced gemini-3-flash-preview curation.*
- [x] Viral analysis using "Social Media Strategist" prompt framing
- [x] Hook/Retention/Trigger scoring with structured JSON output

### ✅ Milestone 4: Premium UI/UX (COMPLETE)
*Goal: Build the world-class Zinc/Slate dashboard.*
- [x] Modern SaaS Design System (Glassmorphism)
- [x] Real-time status tracker via `st.status`
- [x] State-persistent result management

### ✅ Milestone 5: Hardening & Verification (COMPLETE)
*Goal: Production readiness.*
- [x] Unit & Integration Tests (17 passing)
- [x] Error Resilience (Retries, Fallbacks)
- [x] Documentation (README.md, walkthrough.md)

---

### ✅ Milestone 6: Refactoring & Robustness (COMPLETE)
*Goal: Pay down technical debt and ensure enterprise-grade stability.*
- [x] **Smart Auto-Crop with Fallback**: Intelligent face tracking (MediaPipe) with graceful degradation to center crop if dependencies missing.
- [x] **Clean Architecture Enforcement**: Introduced `VideoService` (Application Layer) to decouple UI from Infrastructure logic.
- [x] **Configuration Management**: Centralized FFmpeg settings (presets, bitrates) in `settings.py`.
- [x] **Dependency Hardening**: Fixed circular imports and handled optional CV dependencies.
- [x] **UI Interactivity**: Activated Preview and Export actions with proper feedback loops.

### ✅ Milestone 7: Pre-Launch Polish & Final Fixes (COMPLETE)
*Goal: Address critical bug fixes, security, and stability issues prior to launch.*
- [x] **Windows Path Compatibility**: Fixed FFmpeg/Subtitle path escaping for Windows environments.
- [x] **Concurrency Management**: Resolved file locking (WinError 32) errors during parallel downloads.
- [x] **Resource Cleanup**: Automated termination of zombie processes (Port 8501, orphaned FFmpeg).
- [x] **Security Hardening**: Applied input validation and dependency pinning.

### ✅ Milestone 8: Static Analysis & Architectural Hardening (COMPLETE)
*Goal: Address technical debt identified in QA Audit and enforce SOLID principles.*
- [x] **God Class Deconstruction**: Decomposed `PipelineEngine` into focused services (`SmartCropper`, `SubtitleService`).
- [x] **Dependency Injection**: Refined orchestration layer for better testability.
- [x] **Strict Layer Boundaries**: Removed business logic leaks from the UI controller.
- [x] **Verified Stability**: Comprehensive regression testing confirming no side effects.

### ✅ Milestone 9: Compatibility & UX Calibration (COMPLETE)
*Goal: Ensure seamless operation on diverse hardware and refine user flow.*
- [x] **CUDA Robustness**: Implemented automatic CPU fallback for Whisper to handle incompatible GPU architectures (e.g., RTX 5050).
- [x] **Pre-Generation Style Selection**: Optimized UX flow by allowing users to select caption styles before clips are created.
- [x] **End-to-End Style Propagation**: Updated Domain Context, Service, and Pipeline layers to respect user-selected styles.


### ✅ Milestone 10: Advanced Transcription & Alignment (COMPLETE)
*Goal: Achieve frame-perfect subtitle synchronization.*
- [x] **WhisperX Migration**: Replaced standard Whisper with WhisperX for improved timestamp accuracy.
- [x] **Phoneme Alignment**: Integrated `Wav2Vec2` alignment model to correct timestamp drift.
- [x] **VRAM Optimization**: Implemented INT8 quantization to ensure `Large-v3` model fits in 8GB VRAM (RTX 5050).
- [x] **Verified Logic**: Comprehensive unit tests for the two-step transcription/alignment pipeline.

---

### ✅ Milestone 11: Connectivity Audit & Data Flow Integrity (COMPLETE)
*Goal: Audit the client-server handshake for race conditions, null safety, and exception propagation.*
- [x] **PyTorch 2.6 Compatibility**: Resolved breaking change in model loading via `safe_globals` allowlisting.
- [x] **Exception Mapping**: Expanded frontend logic to catch and map specific backend errors (`DownloadError`, `FFmpegError`).
- [x] **Null/Undefined Safety**: Implemented `_get_video_id` helper in pipeline engine to prevent `AttributeError` on partially missing metadata.
- [x] **Race Condition Hardening**: Added lock guards to `run_sync` to prevent concurrent pipeline execution from rapid user input.
- [x] **DRY Error Handling**: Centralized error sanitization in `error_utils.py` to prevent internal path leaks.

---


## 🔧 Technical Stack
- **Framework**: Streamlit (Front-end), `ThreadPoolExecutor` (Backend)
- **AI Analytics**: `gemini-3.5-flash` (High Speed Curation)
- **Transcription**: `WhisperX` (Large-v3 + Phoneme Alignment)
- **Media**: FFmpeg (ASS Subtitles), OpenCV/Mediapipe (Smooth Tracking + Fallback)
- **Caption Styles**: 10 predefined templates (Hormozi, MrBeast, etc.)
- **Data**: SQLModel + SQLite
- **Validation**: Pydantic V2
- **Environment**: Python 3.12+ (Pinned)
