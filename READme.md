🎧 AI Stem Separation Engine (PoC)This project outlines a scalable, asynchronous microservice architecture for high-quality music source separation (stem creation). It utilizes modern TypeScript/React for the front end and containerized Python for heavy machine learning computation, ensuring a responsive user experience while handling intensive, long-running tasks.1. Project StructureThe project is structured into three main layers: 

Client (Next.js/React), Orchestrator (Next.js API/Node.js), and Compute Worker (Docker/Python)./ai-stem-separator-engine
├── src/
│ ├── app/
│ │ ├── api/
│ │ │ └── jobs/
│ │ │ ├── [jobId]/route.ts // 3. Status Polling API
│ │ │ └── route.ts // 2. Job Submission API
│ │ └── page.tsx // 1. React Client App
│ └── lib/
│ └── jobService.ts // TypeScript Types & Mocks (DB/Queue Interface)
└── worker/
├── Dockerfile // 4. Python Compute Environment Setup
├── requirements.txt // Python Dependencies (Spleeter, Open-Unmix)
└── worker_script.py // 5. Core Python Processing Logic 2. Architectural Design Summary: Asynchronous MicroserviceLayerTechnologyRole & FunctionKey FeaturesClientReact / Tanstack QueryInitiates file upload, receives a jobId, and polls the Orchestrator API for detailed, real-time status updates.Progress bar, detailed step messages, visual artifact warnings.OrchestratorNext.js API / Node.jsManages the job lifecycle (storage, database record, queue dispatch) and serves job status updates to the client.Decoupled via a Queue (Redis/SQS). Scalable horizontally by adding more workers.Compute WorkerDocker / Python (Spleeter/UMX)Executes the heavy ML models (Demucs/Spleeter/Open-Unmix), downloads input, processes audio, uploads stems, and sends diagnostic updates back.Error handling, structured artifact checks (e.g., Residual Energy), resource isolation.3. Critical Implementation DetailsAsynchronous Processing: The client relies entirely on Tanstack Query polling (refetchInterval) using the jobId to avoid blocking the UI during the long-running ML process.Quality & Debugging Feedback: The JobRecord is enriched with:currentStep: Provides real-time context (e.g., "Demucs: Processing Segment 12/85").progressPercentage: Provides a visual status indicator.diagnosticLog: Captures structured JSON warnings (e.g., "VOCAL_BLEED") from the Python worker, which are then parsed and displayed prominently in the React UI as Artifact Warnings.Horizontal Scaling: The Compute Worker is containerized with Docker and listens to a Queue. Scaling is achieved simply by deploying multiple identical worker containers to a service like AWS ECS or Google Cloud Run.
