import { NextResponse } from 'next/server';
import { getJobById } from '@/lib/jobService';

/**
 * Handles status queries for a specific job ID.
 * @param request The incoming Next.js Request object.
 * @param params Contains the dynamic route segment { jobId }.
 */
export async function GET(
  request: Request,
  { params }: { params: { jobId: string } }
) {
  try {
    const { jobId } = params;
    
    if (!jobId) {
        return NextResponse.json({ error: 'Job ID is required.' }, { status: 400 });
    }

    const job = await getJobById(jobId);

    if (!job) {
      return NextResponse.json({ error: 'Job not found.' }, { status: 404 });
    }

    // Return the full job record, including diagnostics and progress
    return NextResponse.json(job, { status: 200 });

  } catch (error) {
    console.error(`Error fetching job status for ${params.jobId}:`, error);
    return NextResponse.json({ error: 'Internal server error.' }, { status: 500 });
  }
}
