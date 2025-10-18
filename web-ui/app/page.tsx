'use client';

import React, { useState, useCallback } from 'react';
import { useMutation } from '@tanstack/react-query';

// Import tier information
const MODEL_TIERS = {
  fast: {
    name: 'Fast',
    description: 'Quick processing with good quality',
    time: '~30-60s for 4min song',
    stems: 4,
    instruments: ['drums', 'bass', 'other', 'vocals'],
    icon: '⚡',
    color: 'green'
  },
  medium: {
    name: 'Medium',
    description: 'Balanced quality and speed',
    time: '~60-90s for 4min song',
    stems: 4,
    instruments: ['drums', 'bass', 'other', 'vocals'],
    icon: '⚖️',
    color: 'blue'
  },
  slow: {
    name: 'Slow',
    description: 'Maximum accuracy with 6 stems',
    time: '~2-3min for 4min song',
    stems: 6,
    instruments: ['drums', 'bass', 'other', 'vocals', 'guitar', 'piano'],
    icon: '🎯',
    color: 'purple'
  }
};

type TierKey = keyof typeof MODEL_TIERS;

export default function StemSeparatorPage() {
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [selectedTier, setSelectedTier] = useState<TierKey>('fast');
  const [recommendation, setRecommendation] = useState<string | null>(null);

  // Analyze audio file and recommend tier
  const analyzeAudio = useCallback((file: File) => {
    // Simple heuristic based on file size and duration
    const fileSizeMB = file.size / (1024 * 1024);

    // Estimate duration (rough approximation: 1MB ≈ 1 minute for MP3)
    const estimatedDuration = fileSizeMB;

    if (estimatedDuration < 3) {
      setRecommendation('fast');
    } else if (estimatedDuration < 5) {
      setRecommendation('medium');
    } else {
      setRecommendation('slow');
    }
  }, []);

  const handleFileSelect = useCallback((e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      setSelectedFile(file);
      analyzeAudio(file);
    }
  }, [analyzeAudio]);

  const submitMutation = useMutation({
    mutationFn: async () => {
      if (!selectedFile) throw new Error('No file selected');

      const formData = new FormData();
      formData.append('file', selectedFile);
      formData.append('tier', selectedTier);

      const response = await fetch('/api/separate', {
        method: 'POST',
        body: formData
      });

      if (!response.ok) {
        throw new Error('Separation failed');
      }

      return response.json();
    }
  });

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900">
      <div className="container mx-auto px-4 py-12">
        {/* Header */}
        <div className="text-center mb-12">
          <h1 className="text-5xl font-bold text-white mb-4">
            🎵 AI Stem Separator
          </h1>
          <p className="text-xl text-gray-300">
            Separate music into individual instrument tracks using AI
          </p>
        </div>

        {/* Main Card */}
        <div className="max-w-4xl mx-auto bg-white/10 backdrop-blur-lg rounded-2xl shadow-2xl p-8">
          {/* File Upload */}
          <div className="mb-8">
            <label className="block text-white text-lg font-semibold mb-4">
              1. Upload Audio File
            </label>
            <div className="relative">
              <input
                type="file"
                accept="audio/*"
                onChange={handleFileSelect}
                className="block w-full text-sm text-gray-300
                  file:mr-4 file:py-3 file:px-6
                  file:rounded-full file:border-0
                  file:text-sm file:font-semibold
                  file:bg-purple-500 file:text-white
                  hover:file:bg-purple-600
                  file:cursor-pointer cursor-pointer
                  file:transition-all"
              />
            </div>
            {selectedFile && (
              <div className="mt-3 text-gray-300 text-sm">
                Selected: <span className="font-medium">{selectedFile.name}</span>
                {' '}({(selectedFile.size / (1024 * 1024)).toFixed(2)} MB)
              </div>
            )}
          </div>

          {/* Tier Selection */}
          <div className="mb-8">
            <label className="block text-white text-lg font-semibold mb-4">
              2. Choose Quality Tier
              {recommendation && (
                <span className="ml-3 text-sm font-normal text-yellow-300">
                  💡 Recommended: {MODEL_TIERS[recommendation].name}
                </span>
              )}
            </label>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              {(Object.keys(MODEL_TIERS) as TierKey[]).map((tier) => {
                const info = MODEL_TIERS[tier];
                const isSelected = selectedTier === tier;
                const isRecommended = recommendation === tier;

                return (
                  <button
                    key={tier}
                    onClick={() => setSelectedTier(tier)}
                    className={`relative p-6 rounded-xl transition-all transform hover:scale-105
                      ${isSelected
                        ? 'bg-gradient-to-br from-purple-500 to-pink-500 shadow-lg ring-4 ring-purple-300'
                        : 'bg-white/5 hover:bg-white/10'
                      }
                      ${isRecommended && !isSelected ? 'ring-2 ring-yellow-400' : ''}
                    `}
                  >
                    {isRecommended && (
                      <div className="absolute -top-2 -right-2 bg-yellow-400 text-black text-xs font-bold px-2 py-1 rounded-full">
                        RECOMMENDED
                      </div>
                    )}

                    <div className="text-4xl mb-2">{info.icon}</div>
                    <h3 className="text-xl font-bold text-white mb-2">
                      {info.name}
                    </h3>
                    <p className="text-sm text-gray-300 mb-3">
                      {info.description}
                    </p>
                    <div className="text-xs text-gray-400 space-y-1">
                      <div>{info.time}</div>
                      <div>{info.stems} stems</div>
                      <div className="text-gray-500 italic">
                        {info.instruments.join(', ')}
                      </div>
                    </div>
                  </button>
                );
              })}
            </div>
          </div>

          {/* Submit Button */}
          <div className="text-center">
            <button
              onClick={() => submitMutation.mutate()}
              disabled={!selectedFile || submitMutation.isPending}
              className="px-8 py-4 bg-gradient-to-r from-purple-500 to-pink-500
                text-white font-bold text-lg rounded-full
                hover:from-purple-600 hover:to-pink-600
                disabled:opacity-50 disabled:cursor-not-allowed
                transition-all transform hover:scale-105
                shadow-lg"
            >
              {submitMutation.isPending ? (
                <span className="flex items-center gap-2">
                  <svg className="animate-spin h-5 w-5" viewBox="0 0 24 24">
                    <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
                    <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
                  </svg>
                  Processing...
                </span>
              ) : (
                '🚀 Separate Stems'
              )}
            </button>
          </div>

          {/* Status/Results */}
          {submitMutation.isSuccess && (
            <div className="mt-8 p-6 bg-green-500/20 border border-green-500/50 rounded-xl">
              <h3 className="text-xl font-bold text-green-300 mb-3">
                ✅ Separation Complete!
              </h3>
              <div className="text-gray-300">
                Your stems are ready for download.
              </div>
            </div>
          )}

          {submitMutation.isError && (
            <div className="mt-8 p-6 bg-red-500/20 border border-red-500/50 rounded-xl">
              <h3 className="text-xl font-bold text-red-300 mb-3">
                ❌ Error
              </h3>
              <div className="text-gray-300">
                {submitMutation.error?.message || 'Failed to process audio'}
              </div>
            </div>
          )}
        </div>

        {/* Info Section */}
        <div className="max-w-4xl mx-auto mt-8 text-center text-gray-400 text-sm">
          <p>Powered by Demucs AI • Running locally on your M1 Max</p>
        </div>
      </div>
    </div>
  );
}
