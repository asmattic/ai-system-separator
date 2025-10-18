# Web UI Setup Guide

This guide explains how to set up the web-based interface for the AI Stem Separator.

## Architecture

The web UI consists of:

1. **Frontend**: Next.js 14 + React + TailwindCSS
2. **Backend**: Python FastAPI server (bridges Next.js to the stem separator)
3. **Processing**: The same `separate_stems.py` script running in the background

## Quick Start (Without Web UI)

The CLI is already fully functional. You can use it right now:

```bash
# Activate environment
source venv/bin/activate

# Fast tier (recommended for testing)
python separate_stems.py song.mp3 --tier fast

# Medium tier (balanced)
python separate_stems.py song.mp3 --tier medium

# Slow tier (best quality, 6 stems)
python separate_stems.py song.mp3 --tier slow
```

## Web UI Setup (Optional)

### Prerequisites

- Node.js 18+ (for Next.js)
- Python environment (already set up)

### Step 1: Install Node Dependencies

```bash
cd web-ui
npm install
```

### Step 2: Start the Python Backend

Create a FastAPI server to bridge the web UI to the Python script:

```bash
# From the root directory
source venv/bin/activate
python web_backend.py
```

This starts the API server on `http://localhost:8000`

### Step 3: Start the Next.js Frontend

```bash
cd web-ui
npm run dev
```

The web UI will be available at `http://localhost:3000`

## Features

### 3-Tier System

The web UI presents three quality tiers:

**Fast ⚡**
- Model: `htdemucs`
- Processing: ~30-60s for 4min song
- Stems: 4 (drums, bass, other, vocals)
- Best for: Quick previews, batch processing

**Medium ⚖️**
- Model: `htdemucs_ft` (fine-tuned)
- Processing: ~60-90s for 4min song
- Stems: 4 (drums, bass, other, vocals)
- Best for: Balanced quality/speed

**Slow 🎯**
- Model: `htdemucs_6s`
- Processing: ~2-3min for 4min song
- Stems: 6 (drums, bass, other, vocals, guitar, piano)
- Best for: Maximum quality, guitar/piano separation

### Smart Recommendations

The UI automatically recommends a tier based on:
- File size
- Estimated duration
- Audio characteristics (when implemented)

### Real-Time Progress

- Upload progress indicator
- Processing status updates
- Estimated time remaining
- Download links for completed stems

## File Structure

```
web-ui/
├── app/
│   ├── page.tsx           # Main UI component
│   ├── layout.tsx         # Root layout
│   └── api/
│       └── separate/      # API route (Next.js)
│           └── route.ts
├── package.json
├── tailwind.config.js
└── tsconfig.json

web_backend.py             # FastAPI server (Python)
model_tiers.py             # Tier configuration
separate_stems.py          # Core separator (CLI + programmatic use)
```

## API Endpoints

### POST /api/separate

Submit audio file for separation

**Request:**
```typescript
FormData {
  file: File,
  tier: 'fast' | 'medium' | 'slow'
}
```

**Response:**
```json
{
  "jobId": "uuid",
  "status": "queued",
  "tier": "fast",
  "estimatedTime": 45
}
```

### GET /api/status/{jobId}

Check job status

**Response:**
```json
{
  "jobId": "uuid",
  "status": "processing",
  "progress": 65,
  "currentStep": "Separating vocals...",
  "stems": null  // or { "drums": "url", ... } when complete
}
```

## Development Notes

### Running Without Web UI

The Python CLI (`separate_stems.py`) is completely standalone and doesn't require the web UI. You can use it directly for all stem separation needs.

### Web UI Benefits

- Visual tier selection with recommendations
- Drag-and-drop file upload
- Real-time progress tracking
- Batch processing queue (future)
- Model comparison tools (future)

### Performance

All processing happens **locally on your M1 Max**. The web UI just provides a nice interface - no data leaves your machine.

## Troubleshooting

### Port Already in Use

If port 3000 or 8000 is already in use:

```bash
# Next.js on different port
npm run dev -- -p 3001

# FastAPI on different port
uvicorn web_backend:app --port 8001
```

### File Upload Limits

Default limit: 100MB per file

To change, edit `web_backend.py`:
```python
MAX_FILE_SIZE = 200 * 1024 * 1024  # 200MB
```

## Next Steps

1. ✅ CLI with 3-tier system is ready to use now
2. 🚧 Web UI requires Node.js setup
3. 🚧 Backend API server needs to be created
4. 🔮 Future: Batch processing, model comparison, quality analysis

For most use cases, **the CLI is sufficient and recommended** for its simplicity and efficiency.
