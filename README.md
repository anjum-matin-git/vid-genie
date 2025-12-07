# 🎬 VideoAI - AI Video Creator

Create viral YouTube Shorts with AI-powered video generation.

## Features

- 🔍 **Viral Research** - AI finds trending angles and hooks
- ✍️ **Script Generation** - Compelling narration with Gemini
- 🎙️ **Voice Selection** - 6 different voice tones (ElevenLabs)
- 🎬 **Video Generation** - Google Veo AI video
- 📝 **Viral Subtitles** - Yellow, bold captions
- 🎞️ **Auto Assembly** - Complete video with audio + subtitles

## Tech Stack

### Backend
- FastAPI (Python)
- SQLAlchemy + SQLite
- JWT Authentication

### Frontend
- React + TypeScript
- Vite
- TailwindCSS
- React Router

### AI Services
- Google Gemini 2.0 Flash (scripts)
- Google Veo 2 (video)
- Google Imagen 3 (images)
- ElevenLabs (voiceover)
- OpenAI Whisper (subtitles)

## Quick Start

### 1. Install Dependencies

```bash
# Backend
cd video-agent
pip install -r requirements.txt

# Frontend
cd frontend
npm install
```

### 2. Set Environment Variables

```bash
# Windows PowerShell
$env:GOOGLE_API_KEY="your-google-api-key"
$env:ELEVENLABS_API_KEY="your-elevenlabs-key"
$env:SECRET_KEY="your-jwt-secret-key"
```

### 3. Start Backend

```bash
cd video-agent
uvicorn backend.main:app --reload --port 8000
```

### 4. Start Frontend

```bash
cd video-agent/frontend
npm run dev
```

### 5. Open App

Visit: http://localhost:3000

## API Endpoints

### Authentication
- `POST /api/auth/signup` - Register new user
- `POST /api/auth/login` - Login and get token
- `GET /api/auth/me` - Get current user

### Videos
- `POST /api/videos` - Create video
- `GET /api/videos` - List all videos
- `GET /api/videos/{id}` - Get video
- `GET /api/videos/{id}/download` - Download video
- `DELETE /api/videos/{id}` - Delete video

## Project Structure

```
video-agent/
├── agent/                 # AI Agent modules
│   ├── autonomous_agent.py
│   ├── viral_researcher.py
│   ├── topic_analyzer.py
│   ├── script_writer.py
│   ├── voice_selector.py
│   ├── voiceover_generator.py
│   ├── subtitle_generator.py
│   ├── video_generator.py
│   ├── image_generator.py
│   └── video_assembler.py
├── backend/               # FastAPI backend
│   ├── main.py
│   ├── database.py
│   ├── auth.py
│   └── schemas.py
├── frontend/              # React frontend
│   ├── src/
│   │   ├── pages/
│   │   ├── components/
│   │   └── api.ts
│   └── package.json
├── output/                # Generated videos
└── requirements.txt
```

## License

MIT
