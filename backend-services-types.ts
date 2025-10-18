// --- Core Types for Job Management ---

export enum JobStatus {
  QUEUED = 'QUEUED',
  DOWNLOADING = 'DOWNLOADING',
  PROCESSING = 'PROCESSING',
  UPLOADING = 'UPLOADING',
  COMPLETE = 'COMPLETE',
  FAILED = 'FAILED',
}

export type StemType = 'vocals' | 'drums' | 'bass' | 'other' | 'piano' | 'guitar';

export interface JobRecord {
  jobId: string;
  status: JobStatus;
  createdAt: Date;
  updatedAt: Date;
  inputPath: string;
  model: string;
  
  // --- Enhanced Feedback Fields ---
  currentStep: string;
  progressPercentage: number;
  diagnosticLog: string[]; // Stores timestamped events and structured warnings
  
  errorMessage?: string; 
  outputStems: Partial<Record<StemType, string>>;
}

// --- MOCK SERVICE IMPLEMENTATIONS (Simplified for focus) ---
const jobDatabase = new Map<string, JobRecord>();
// ... (createJob, getJobById, uploadFileToStorage remain the same)

// Simulates the worker sending an update package back to the Orchestrator
const updateJobRecord = (jobId: string, updates: Partial<JobRecord>, logEntry?: string) => {
    const job = jobDatabase.get(jobId);
    if (!job) return;

    // Apply updates
    Object.assign(job, updates, { updatedAt: new Date() });

    // Handle diagnostic logging gracefully
    if (logEntry) {
        if (!job.diagnosticLog) job.diagnosticLog = [];
        const timestampedLog = `[${new Date().toLocaleTimeString()}] ${logEntry}`;
        job.diagnosticLog.push(timestampedLog);
    }
};


// --- Worker Simulation (For Demo Only) ---
// This is simulating the Python worker's logic from worker_script.py
const simulateWorkerProcessing = async (jobId: string, model: string) => {
  // 1. QUEUED -> DOWNLOADING
  updateJobRecord(jobId, { status: JobStatus.DOWNLOADING, currentStep: 'Starting download from S3...', progressPercentage: 10 });
  await new Promise(resolve => setTimeout(resolve, 1500));
  
  // 2. DOWNLOADING -> PROCESSING
  updateJobRecord(jobId, { status: JobStatus.PROCESSING, currentStep: 'Initializing model and weights.', progressPercentage: 20 }, 'TensorFlow/PyTorch environment loaded successfully.');
  
  // 3. PROCESSING Loop Simulation
  const steps = 70; // From 20% to 90%
  for (let i = 1; i <= 5; i++) {
      const currentProgress = 20 + i * (steps / 5);
      const stepMsg = model === 'spleeter' 
          ? `Spleeter: Processing short-time Fourier transform (STFT), chunk ${i}/5...` 
          : `Open-Unmix: Running LSTM inference on time-domain block ${i}/5...`;

      updateJobRecord(jobId, { currentStep: stepMsg, progressPercentage: currentProgress });
      await new Promise(resolve => setTimeout(resolve, 1500));
  }
  
  // --- CRITICAL STAGE: ARTIFACT CHECK SIMULATION ---
  // The Python worker has finished processing and runs objective checks.
  const artifactWarning = JSON.stringify({
      type: "WARNING",
      code: "VOCAL_BLEED",
      message: `High residual energy (RSE=5.2dB) detected in vocal stem. Potential instrumental bleed through. Try the ${model === 'spleeter' ? 'open_unmix' : 'spleeter'} model next.`
  });
  
  updateJobRecord(jobId, { currentStep: 'Finalizing separation and running artifact checks.', progressPercentage: 90 }, 'Separation complete. Checking for artifacts...');
  updateJobRecord(jobId, {}, artifactWarning); // Inject the structured diagnostic warning
  
  // 4. PROCESSING -> UPLOADING
  updateJobRecord(jobId, { status: JobStatus.UPLOADING, currentStep: 'Uploading 4 stems to S3 bucket...', progressPercentage: 95 });
  await new Promise(resolve => setTimeout(resolve, 1500));

  // 5. UPLOADING -> COMPLETE
  const outputStems = {
    vocals: `https://storage.cloud.com/stems/${jobId}_vocals.wav`,
    drums: `https://storage.cloud.com/stems/${jobId}_drums.wav`,
    bass: `https://storage.cloud.com/stems/${jobId}_bass.wav`,
    other: `https://storage.cloud.com/stems/${jobId}_other.wav`,
  };
  updateJobRecord(jobId, { status: JobStatus.COMPLETE, currentStep: 'Job complete. Files are ready.', progressPercentage: 100, outputStems });
};

export async function enqueueJob(payload: { jobId: string; filePath: string; model: string }): Promise<void> {
    // In a real app: await queueClient.sendMessage(JSON.stringify(payload));
    console.log(`[QUEUE] Dispatched job: ${payload.jobId}`);
    // For demo, immediately create job and start simulation
    const newJob: JobRecord = {
      jobId: payload.jobId,
      status: JobStatus.QUEUED,
      createdAt: new Date(),
      updatedAt: new Date(),
      inputPath: payload.filePath,
      model: payload.model,
      outputStems: {},
      currentStep: 'Waiting in job queue...',
      progressPercentage: 5,
      diagnosticLog: [],
    };
    jobDatabase.set(payload.jobId, newJob);
    setTimeout(() => simulateWorkerProcessing(payload.jobId, payload.model), 1000);
}
