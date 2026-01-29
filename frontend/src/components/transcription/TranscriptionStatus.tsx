"use client";

import { Progress } from '@/components/ui/progress';
import { JobStatusResponse } from '@/types/transcription';
import { Loader2 } from 'lucide-react';

interface TranscriptionStatusProps {
  status: JobStatusResponse;
}

export function TranscriptionStatus({ status }: TranscriptionStatusProps) {
  const getStatusColor = () => {
    switch (status.status) {
      case 'queued':
        return 'text-blue-400';
      case 'processing':
        return 'text-yellow-400';
      case 'completed':
        return 'text-green-400';
      case 'failed':
        return 'text-red-400';
      default:
        return 'text-gray-400';
    }
  };

  const getStatusIcon = () => {
    switch (status.status) {
      case 'queued':
        return '⏳';
      case 'processing':
        return <Loader2 className="h-5 w-5 animate-spin text-yellow-400" />;
      case 'completed':
        return '✅';
      case 'failed':
        return '❌';
      default:
        return '❓';
    }
  };

  return (
    <div className="glass-panel p-6 rounded-xl space-y-4 shadow-xl border-t border-white/10 animate-in fade-in zoom-in-95 duration-500">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="p-2 rounded-full bg-white/5 ring-1 ring-white/10">
            {getStatusIcon()}
          </div>
          <div>
            <span className={`font-bold text-lg tracking-wide ${getStatusColor()}`}>
              {status.status.charAt(0).toUpperCase() + status.status.slice(1)}
            </span>
            <p className="text-xs text-gray-400 font-medium tracking-wider uppercase opacity-70">Status</p>
          </div>
        </div>
        <div className="text-right">
          <span className="text-2xl font-black text-transparent bg-clip-text bg-gradient-to-r from-white to-gray-400">
            {status.progress}%
          </span>
        </div>
      </div>

      <div className="relative pt-2">
        <div className="overflow-hidden h-4 mb-4 text-xs flex rounded-full bg-gray-900/50 ring-1 ring-white/10 shadow-inner">
          <div
            style={{ width: `${status.progress}%` }}
            className={`
              shadow-none flex flex-col text-center whitespace-nowrap text-white justify-center
              bg-gradient-to-r from-primary via-purple-500 to-secondary relative
              transition-all duration-700 ease-out
            `}
          >
            {/* Shimmer overlay */}
            <div className="absolute inset-0 w-full h-full bg-gradient-to-r from-transparent via-white/30 to-transparent -translate-x-full animate-[shimmer_2s_infinite]" />
          </div>
        </div>
      </div>

      <p className="text-sm text-gray-300 font-medium flex items-center gap-2">
        <span className="w-1.5 h-1.5 rounded-full bg-secondary animate-pulse" />
        {status.message}
      </p>
    </div>
  );
}
