import { NextResponse } from 'next/server';
import { createJob, enqueueJob, uploadFileToStorage } from '@/lib/jobService';
import { v4 as uuidv4 } from 'uuid';

// Max file size for the proof of concept (adjust based on storage/compute limits)
const MAX_FILE_SIZE_MB = 100;
const MAX_FILE_SIZE_BYTES = MAX_FILE_SIZE_MB * 1024 * 1024;

/**
 * Handles file upload, creates a job record, and enqueues the job for processing.
 * @param request The incoming Next.js Request object (expected to contain FormData).
 */
export async function POST(request: Request) {
  try {
    const formData = await request.formData();
    const file = formData.get('file') as File | null;
    const model = formData.get('model') as string | null;

    if (!file || !model) {
      return NextResponse.json({ error: 'Missing file or model in request.' }, { status: 400 });
    }

    if (file.size > MAX_FILE_SIZE_BYTES) {
        return NextResponse.json({ error: `File size exceeds the limit of ${MAX_FILE_SIZE_MB}MB.` }, { status: 413 });
    }

    // 1. Generate unique Job ID and file path
    const jobId = uuidv4();
    const filePath = `raw_audio/${jobId}_${file.name}`;
    
    // 2. Upload file to storage (S3/GCS - mocked here)
    // In a real application, you would stream the file to cloud storage here.
    await uploadFileToStorage(file, filePath);

    // 3. Create initial job record in the database (mocked here)
    await createJob(jobId, filePath, model);
    
    // 4. Dispatch job to the queue
    await enqueueJob({ jobId, filePath, model });

    return NextResponse.json({ jobId, message: 'Job successfully submitted and queued.' }, { status: 202 });
  } catch (error) {
    console.error('Job submission failed:', error);
    return NextResponse.json({ error: 'Internal server error during job submission.' }, { status: 500 });
  }
}
