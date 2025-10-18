'use client';

import React, { useState, useCallback, useMemo } from 'react';
import { useQuery, useMutation, QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { JobStatus, JobRecord, StemType } from '@/lib/jobService'; // Ensure correct path is used
import { Loader2, AlertTriangle, CheckCircle, Download, MonitorPlay } from 'lucide-react'; // Using lucide-react for icons

// Initialize Query Client
const queryClient = new QueryClient();

// --- Core API Functions (remain the same) ---
async function submitJob(data: FormData): Promise<{ jobId: string }> { /* ... */ }
async function fetchJobStatus(jobId: string): Promise<JobRecord> { /* ... */ }

// --- Utility Function to Parse Structured Logs ---
const parseLogEntry = (log: string) => {
  const match = log.match(/\[(.*?)\] (.*)/);
  if (match) {
    const timestamp = match[1];
    const content = match[2];
    try {
      // Attempt to parse structured JSON warnings sent from the worker
      const parsedContent = JSON.parse(content);
      if (parsedContent.type === 'WARNING' || parsedContent.type === 'ERROR') {
        return { timestamp, structured: parsedContent, raw: content };
      }
    } catch (e) {
      // Not a structured JSON log, treat as raw text
      return { timestamp, raw: content };
    }
  }
  return { timestamp: new Date().toLocaleTimeString(), raw: log };
};


// --- Main Application Component ---

const StemSeparatorAppContent: React.FC = () => {
  const [file, setFile] = useState<File | null>(null);
  const [model, setModel] = useState<'spleeter' | 'open_unmix'>('spleeter');
  const [jobId, setJobId] = useState<string | null>(null);

  // ... (jobMutation and jobQuery setup remain the same)

  const handleReset = useCallback(() => {
    setFile(null);
    setJobId(null);
    jobMutation.reset();
    jobQuery.remove();
  }, [jobMutation, jobQuery]);

  const renderIcon = (status: JobStatus) => {
    switch (status) {
      case JobStatus.QUEUED: return <MonitorPlay className="w-6 h-6 text-yellow-500" />;
      case JobStatus.DOWNLOADING: return <Download className="w-6 h-6 text-sky-500" />;
      case JobStatus.PROCESSING:
      case JobStatus.UPLOADING: return <Loader2 className="w-6 h-6 text-blue-500 animate-spin" />;
      case JobStatus.COMPLETE: return <CheckCircle className="w-6 h-6 text-green-500" />;
      case JobStatus.FAILED: return <AlertTriangle className="w-6 h-6 text-red-500" />;
      default: return null;
    }
  }

  const renderStatus = useMemo(() => {
    if (!jobId) return null;

    const job = jobQuery.data || { 
      status: jobMutation.isPending ? JobStatus.QUEUED : JobStatus.QUEUED, 
      progressPercentage: 5, 
      currentStep: 'Submitting file...', 
      diagnosticLog: [] 
    } as Partial<JobRecord>;

    const status = job.status || JobStatus.QUEUED;
    const progress = job.progressPercentage || 5;

    const statusColor = {
      [JobStatus.QUEUED]: 'text-yellow-500',
      [JobStatus.DOWNLOADING]: 'text-sky-500',
      [JobStatus.PROCESSING]: 'text-blue-500',
      [JobStatus.UPLOADING]: 'text-indigo-500',
      [JobStatus.COMPLETE]: 'text-green-500',
      [JobStatus.FAILED]: 'text-red-500',
    }[status] || 'text-gray-500';
    
    // Check for artifact warnings in the log
    const structuredWarnings = job.diagnosticLog?.map(parseLogEntry).filter(log => log.structured?.type === 'WARNING');

    return (
      <div className="space-y-4">
        <p className="font-semibold text-sm text-gray-500 dark:text-gray-400 flex items-center justify-between">
            Job ID: {jobId.substring(0, 8)}...
            {renderIcon(status)}
        </p>
        
        <div className="flex justify-between items-center">
            <p className={`text-2xl font-bold ${statusColor}`}>
              Status: {status}
            </p>
            {status !== JobStatus.COMPLETE && status !== JobStatus.FAILED && (
                <span className="text-3xl font-extrabold text-indigo-600 dark:text-indigo-400">
                    {progress.toFixed(0)}%
                </span>
            )}
        </div>

        {/* Detailed Progress Bar */}
        {(status !== JobStatus.COMPLETE && status !== JobStatus.FAILED) && (
          <>
            <div className="w-full bg-gray-200 rounded-full h-2.5 dark:bg-gray-700">
              <div 
                className="h-2.5 rounded-full bg-indigo-500 transition-all duration-500"
                style={{ width: `${progress}%` }}
              ></div>
            </div>
            <p className="text-sm font-medium text-gray-600 dark:text-gray-400">
                <span className="font-semibold">Current Step:</span> <span className="text-indigo-600 dark:text-indigo-400">{job.currentStep || 'Waiting...'}</span>
            </p>
          </>
        )}
        
        {/* --- DYNAMIC ARTIFACT WARNINGS --- */}
        {structuredWarnings && structuredWarnings.length > 0 && (
          <div className="p-3 bg-yellow-100 border border-yellow-400 text-yellow-800 rounded-lg shadow-md">
            <h4 className="font-bold flex items-center">
                <AlertTriangle className="w-5 h-5 mr-2"/>
                Quality Warning Detected
            </h4>
            {structuredWarnings.map((warning, index) => (
              <div key={index} className="mt-2 text-sm">
                <p className="font-semibold">{warning.structured.message}</p>
                <p className="text-xs mt-1 italic">
                    Recommendation: Consider running this file again using the **{warning.structured.message.includes('Spleeter') ? 'Open-Unmix' : 'Spleeter'}** model for better quality control.
                </p>
              </div>
            ))}
          </div>
        )}

        {/* Error Handling and Debugging Feedback */}
        {status === JobStatus.FAILED && (
          <div className="p-4 bg-red-100 border border-red-400 text-red-700 rounded-lg">
            <h4 className="font-bold">🚨 Processing Failed!</h4>
            <p className="text-sm mt-1">Error: {job.errorMessage || 'Unknown error occurred.'}</p>
            <p className="text-xs mt-2">
                Tip: If the error persists, please check the **Diagnostic Log** below for details on the model or file failure.
            </p>
          </div>
        )}

        {/* Display Diagnostic Log for in-depth debugging */}
        {job.diagnosticLog?.length > 0 && (
          <details className="mt-4 text-sm text-gray-500 dark:text-gray-600 cursor-pointer">
              <summary className="font-semibold hover:text-indigo-500 transition">Show Worker Diagnostic Log ({job.diagnosticLog.length} entries)</summary>
              <ul className="mt-2 space-y-1 p-2 bg-gray-100 dark:bg-gray-700 rounded max-h-40 overflow-y-auto">
                  {job.diagnosticLog.map((log, index) => {
                    const parsed = parseLogEntry(log);
                    return (
                        <li key={index} className="font-mono text-xs break-words">
                            <span className="text-gray-400 mr-2">[{parsed.timestamp}]</span>
                            {parsed.structured 
                              ? <span className={`font-bold ${parsed.structured.type === 'WARNING' ? 'text-yellow-600' : 'text-red-600'}`}>{parsed.structured.message}</span>
                              : <span>{parsed.raw}</span>}
                        </li>
                    );
                  })}
              </ul>
          </details>
        )}
      </div>
    );
  }, [jobId, jobMutation.isPending, jobQuery.data]);

  // ... (renderStems and the rest of the component remain the same)
  
  // NOTE: The final export needs to be wrapped in the QueryClientProvider
  // as defined in the initial plan's File 3.
  return ( /* ... JSX structure ... */ );
};

// Wrapper to provide the QueryClientProvider
const StemSeparatorApp: React.FC = () => (
  <html>
    <head>
      <title>AI Stem Separator</title>
      <script src="https://cdn.tailwindcss.com"></script>
      {/* Configure Inter font for Tailwind */}
      <style>{`
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@100..900&display=swap');
        body { font-family: 'Inter', sans-serif; }
      `}</style>
    </head>
    <body className="font-[Inter]">
      <QueryClientProvider client={queryClient}>
        <StemSeparatorAppContent />
      </QueryClientProvider>
    </body>
  </html>
);

export default StemSeparatorApp;
