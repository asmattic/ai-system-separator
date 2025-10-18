# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is an **AI Stem Separation Engine** that separates music tracks into individual instrument stems (vocals, drums, bass, etc.). The project has two components:

1. **Standalone Python Script** (`separate_stems.py`): Production-ready, optimized for Apple Silicon (M1/M2/M3) using Demucs. This is the primary implementation for local use.

2. **Distributed Microservice Architecture** (blueprint files): Proof-of-concept for scalable web service with React UI, Next.js API, and containerized workers. Uses Spleeter/Open-Unmix models.

## Architecture

The system consists of three decoupled layers:

1. **Client Layer** (React/Next.js): Handles file upload and polls for job status using Tanstack Query
2. **Orchestrator Layer** (Next.js API/Node.js): Manages job lifecycle, database records, and queue dispatch
3. **Compute Worker Layer** (Docker/Python): Executes ML models (Spleeter/Open-Unmix) for audio separation

Communication between layers is asynchronous via a message queue (Redis/SQS), enabling horizontal scaling by deploying multiple worker containers.

## Key Data Structure: JobRecord

The entire system revolves around the `JobRecord` type (defined in `backend-services-types.ts`):

- `jobId`: Unique identifier for tracking and storage paths
- `status`: Current state (QUEUED, DOWNLOADING, PROCESSING, UPLOADING, COMPLETE, FAILED)
- `currentStep`: Real-time feedback message displayed to users
- `progressPercentage`: UI progress bar value (0-100)
- `diagnosticLog`: Array of timestamped events and structured JSON warnings from the Python worker
- `outputStems`: Object containing cloud storage URLs for separated audio files

**CRITICAL**: Do not modify the JobRecord schema unless explicitly required for new features, as all three layers depend on this structure.

## File Organization

### Standalone Implementation (Primary)

- `separate_stems.py`: Production-ready CLI for local stem separation with Demucs
- `requirements.txt`: Python dependencies optimized for Apple Silicon
- `setup.sh`: Automated setup script (installs dependencies, configures environment)
- `QUICKSTART.md`: User-facing quick start guide

### Microservice Blueprint (Secondary)

Blueprint files for distributed web service implementation:

- `stem-separation-client-ui.tsx`: Complete React client component with Tanstack Query polling
- `job-submission-api-route.ts`: Next.js API route for file upload and job creation (should be placed at `src/app/api/jobs/route.ts`)
- `job-status-polling-api-route.ts`: Next.js API route for status queries (should be placed at `src/app/api/jobs/[jobId]/route.ts`)
- `backend-services-types.ts`: TypeScript types and mock service implementations (should be placed at `src/lib/jobService.ts`)
- `python-worker-script.py`: Core Python processing logic for the compute worker
- `python-worker-artifact-check.py`: Diagnostic analysis code for detecting audio artifacts
- `compute-worker-docker-file.txt`: Dockerfile for the Python compute environment

## Standalone Script Usage

The primary implementation is `separate_stems.py`, which uses Demucs (the state-of-the-art model for stem separation).

### Quick Start

```bash
# Run setup (only needed once)
./setup.sh

# Activate environment
source venv/bin/activate

# Separate a song (4 stems: vocals, drums, bass, other)
python separate_stems.py song.mp3

# Use 6-stem model (adds guitar, piano)
python separate_stems.py song.mp3 --model htdemucs_6s
```

### Model Selection

- `htdemucs` (default): 4 stems - vocals, drums, bass, other. Fastest, best quality.
- `htdemucs_6s`: 6 stems - adds guitar and piano separation. Slower but more detailed.

### Apple Silicon Optimization

The script automatically uses MPS (Metal Performance Shaders) for GPU acceleration on M1/M2/M3 Macs. Expected performance on M1 Max:
- 4-stem model: ~30-60 seconds for a 3-4 minute song
- 6-stem model: ~60-120 seconds for a 3-4 minute song

First run downloads the model (~300MB), subsequent runs are faster.

## Microservice Architecture (Blueprint)

The Python worker (`python-worker-script.py`) performs these stages:

1. **DOWNLOAD**: Fetches audio from cloud storage (S3/GCS)
2. **PROCESSING**: Runs ML models (Spleeter or Open-Unmix) with progress reporting
3. **ARTIFACT CHECK**: Analyzes separated stems for quality issues (vocal bleed, clipping)
4. **UPLOAD**: Stores output stems in cloud storage
5. **COMPLETE**: Sends final status update with download URLs

### Worker Dependencies

The Python environment requires:
- `python>=3.9`
- ML frameworks: `tensorflow`, `torch`, `torchaudio`
- Models: `spleeter`, `openunmix`
- Audio processing: `ffmpeg-python`
- Cloud storage: `boto3` (AWS) or `google-cloud-storage` (GCP)
- Queue client: `redis`, `pika` (RabbitMQ), or `boto3` (SQS)

### Docker Build

The worker runs in a containerized environment defined in `compute-worker-docker-file.txt`. The Dockerfile:
- Uses Python 3.10-slim base image
- Installs system dependencies (ffmpeg, build tools)
- Installs PyTorch, TensorFlow, Spleeter, and Open-Unmix
- Executes `worker_script.py` as the entry point

## Diagnostic Logging & Artifact Detection

The system includes sophisticated quality analysis:

- **Structured Warnings**: The Python worker sends JSON-formatted diagnostic messages to the orchestrator via `post_status_update()`
- **Residual Energy Analysis**: Measures vocal bleed (instrumental audio leaking into vocal stems)
- **Client Display**: React UI parses structured logs and displays prominent warnings with model recommendations

Example structured warning:
```json
{
  "type": "WARNING",
  "code": "VOCAL_BLEED",
  "message": "High residual energy (RSE=5.2dB) detected in vocal stem. Try the open_unmix model next."
}
```

## Common Development Patterns

### Adding New Job Status Updates

When modifying the worker to add progress updates:

1. Call `post_status_update()` with the current status, step description, and progress percentage
2. Optionally include a `log_entry` parameter for diagnostic information
3. The orchestrator automatically timestamps and appends log entries to `JobRecord.diagnosticLog`

### Horizontal Scaling

To scale the system:

1. Deploy multiple instances of the Docker worker container
2. Connect all workers to the same message queue (Redis/SQS)
3. Workers will automatically consume jobs from the queue in parallel

### Client Polling Behavior

The React client uses Tanstack Query with `refetchInterval` to poll the status API every few seconds. The polling continues until the job reaches `COMPLETE` or `FAILED` status.

## Integration Notes

This is a **proof-of-concept with mock implementations**:

- `backend-services-types.ts` includes a `simulateWorkerProcessing()` function that mocks the worker behavior for demo purposes
- Real implementations require:
  - Actual cloud storage integration (S3/GCS upload/download)
  - Database for persistent job records (PostgreSQL/MongoDB)
  - Message queue setup (Redis, SQS, RabbitMQ)
  - Worker-to-orchestrator communication (HTTP callbacks or queue-based updates)

## Critical Failure Points

When debugging issues, check these common failure points:

1. **File Download/Upload**: S3/GCS permissions or ffmpeg codec issues
2. **GPU Initialization**: CUDA/PyTorch driver compatibility in Docker container
3. **Queue Connectivity**: Worker unable to connect to Redis/SQS (check network/credentials)
4. **Model Loading**: TensorFlow/PyTorch model weights missing or incompatible versions
5. **Memory Issues**: Large audio files causing OOM errors in worker container
