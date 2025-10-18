🤖 AGENT CONTEXT: AI STEM SEPARATION ENGINE

🎯 PROJECT GOAL

Create a highly scalable, asynchronous service to separate music tracks into individual instrument stems (vocals, drums, bass, other) using advanced open-source AI models (Spleeter and Open-Unmix).

💡 ARCHITECTURE PRIMER

The system is a distributed microservice:

CLIENT (src/app/page.tsx): React/Tanstack Query handles polling based on a jobId.

ORCHESTRATOR (Node/Next.js APIs): Manages job records and communication.

COMPUTE WORKER (Python/Docker): Executes the heavy ML logic.

The layers are decoupled via a Message Queue (simulated in jobService.ts).

🧱 CRITICAL DATA STRUCTURES

The entire system revolves around the TypeScript JobRecord (defined in src/lib/jobService.ts). DO NOT modify this schema unless required for new features.

Field

Type

Importance

jobId

string

Unique primary key. Used for all polling and storage paths.

status

JobStatus (Enum)

Current state (QUEUED, PROCESSING, COMPLETE, FAILED).

currentStep

string

Real-time user feedback during PROCESSING.

progressPercentage

number

UI progress bar value.

diagnosticLog

string[]

CRITICAL for debugging. Contains structured JSON warnings and raw logs from the Python worker.

outputStems

Object

S3/GCS URLs for finalized stem files.

⚙️ WORKER INSTRUCTIONS (PYTHON LOGIC)

The Python worker (worker_script.py) is the computational bottleneck and is built inside a Docker container.

Models: The worker must correctly invoke either Spleeter (TensorFlow) or Open-Unmix (PyTorch) based on the model field in the job payload.

Artifact Check: The worker must include logic to calculate objective metrics (e.g., Residual Energy) after separation to detect high vocal bleed or other artifacts.

Reporting: If an artifact is detected, the worker must send a structured JSON log entry back to the Orchestrator, which is then surfaced to the user via the diagnosticLog.

{ "type": "WARNING", "code": "VOCAL_BLEED", "message": "..." }


⚠️ COMMON FAILURE POINTS FOR DEBUGGING

File Read/Write: Issues with S3/GCS permissions or ffmpeg during download/upload.

CUDA/GPU: Python worker fails to initialize PyTorch/TensorFlow due to container or driver issues (Check Dockerfile first).

Queue Timeout: Jobs sit too long in the queue without being processed by a worker. Debug worker connectivity (r.blpop).