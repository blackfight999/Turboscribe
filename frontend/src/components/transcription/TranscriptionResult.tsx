"use client";

import { useState } from 'react';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { TranscriptionResult as TranscriptionResultType } from '@/types/transcription';
import { Copy, Download, Check } from 'lucide-react';

interface TranscriptionResultProps {
  result: TranscriptionResultType;
}

export function TranscriptionResult({ result }: TranscriptionResultProps) {
  const [copied, setCopied] = useState(false);

  const handleCopy = async () => {
    if (result.transcription) {
      await navigator.clipboard.writeText(result.transcription);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    }
  };

  const handleDownload = () => {
    if (result.transcription) {
      const blob = new Blob([result.transcription], { type: 'text/plain' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `transcription-${result.job_id}.txt`;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      URL.revokeObjectURL(url);
    }
  };

  if (result.status === 'failed') {
    return (
      <Card className="glass-panel border-red-500/50 shadow-[0_0_30px_rgba(239,68,68,0.2)] animate-in slide-in-from-bottom-4 duration-500">
        <CardHeader>
          <CardTitle className="text-red-400 flex items-center gap-2 text-2xl font-bold">
            <span className="p-2 rounded-full bg-red-500/10 ring-1 ring-red-500/20">❌</span>
            Transcription Failed
          </CardTitle>
        </CardHeader>
        <CardContent>
          <p className="text-base text-gray-300 font-medium bg-red-950/30 p-4 rounded-lg border border-red-500/20">
            {result.error}
          </p>
        </CardContent>
      </Card>
    );
  }

  if (!result.transcription) {
    return null;
  }

  return (
    <Card className="glass-panel border-green-500/30 shadow-[0_0_50px_rgba(34,197,94,0.15)] animate-in slide-in-from-bottom-8 duration-700">
      <div className="absolute top-0 right-0 p-32 opacity-10 bg-gradient-to-br from-green-500 to-emerald-500 blur-3xl rounded-full pointer-events-none" />

      <CardHeader className="relative z-10">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div>
            <CardTitle className="flex items-center gap-3 text-2xl text-green-400 font-bold mb-1">
              <span className="p-2 rounded-full bg-green-500/10 ring-1 ring-green-500/20">✅</span>
              Transcription Complete
            </CardTitle>
            {(result.detected_language || result.duration) && (
              <div className="flex gap-4 text-sm text-gray-400 font-medium ml-12">
                {result.detected_language && (
                  <span className="flex items-center gap-1">
                    <span className="w-1 h-1 rounded-full bg-gray-500" />
                    Language: <span className="text-gray-300">{result.detected_language}</span>
                  </span>
                )}
                {result.duration && (
                  <span className="flex items-center gap-1">
                    <span className="w-1 h-1 rounded-full bg-gray-500" />
                    Duration: <span className="text-gray-300">{result.duration.toFixed(1)}s</span>
                  </span>
                )}
              </div>
            )}
          </div>

          <div className="flex gap-2">
            <Button
              variant="outline"
              size="sm"
              onClick={handleCopy}
              disabled={copied}
              className="font-semibold border-white/10 bg-white/5 hover:bg-white/10 hover:text-white text-gray-300 transition-all active:scale-95"
            >
              {copied ? (
                <>
                  <Check className="h-4 w-4 mr-2 text-green-400" />
                  Copied!
                </>
              ) : (
                <>
                  <Copy className="h-4 w-4 mr-2" />
                  Copy Text
                </>
              )}
            </Button>
            <Button
              variant="default"
              size="sm"
              onClick={handleDownload}
              className="font-semibold bg-gradient-to-r from-blue-600 to-cyan-600 hover:shadow-lg hover:shadow-cyan-500/25 border-0"
            >
              <Download className="h-4 w-4 mr-2" />
              Download
            </Button>
          </div>
        </div>
      </CardHeader>
      <CardContent className="relative z-10">
        <div className="relative group">
          <div className="absolute inset-0 bg-gradient-to-b from-primary/5 to-transparent rounded-xl pointer-events-none" />
          <div className="bg-black/20 p-6 rounded-xl border border-white/5 shadow-inner max-h-[500px] overflow-y-auto">
            <p className="whitespace-pre-wrap text-base leading-relaxed text-gray-200 font-light tracking-wide">
              {result.transcription}
            </p>
          </div>
        </div>
      </CardContent>
    </Card>
  );
}
