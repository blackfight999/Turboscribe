"use client";

import { useState, useEffect } from 'react';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { URLInput } from '@/components/transcription/URLInput';
import { LanguageSelector } from '@/components/transcription/LanguageSelector';
import { TranscriptionStatus } from '@/components/transcription/TranscriptionStatus';
import { TranscriptionResult } from '@/components/transcription/TranscriptionResult';
import { useSubmitTranscription, useJobStatus, useJobResult } from '@/hooks/useTranscription';
import { isValidUrl } from '@/lib/validators';
import { Language } from '@/types/transcription';
import { Loader2 } from 'lucide-react';

export function TranscriptionForm() {
  const [url, setUrl] = useState('');
  const [language, setLanguage] = useState<Language>('auto');
  const [currentJobId, setCurrentJobId] = useState<string | null>(null);
  const [showResult, setShowResult] = useState(false);

  const submitMutation = useSubmitTranscription();

  const { data: statusData } = useJobStatus(
    currentJobId,
    currentJobId !== null && !showResult
  );

  const { data: resultData } = useJobResult(
    currentJobId,
    statusData?.status === 'completed' || statusData?.status === 'failed'
  );

  // Auto-show result when transcription completes
  useEffect(() => {
    if (resultData && !showResult && (resultData.status === 'completed' || resultData.status === 'failed')) {
      setShowResult(true);
    }
  }, [resultData, showResult]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    if (!isValidUrl(url)) {
      return;
    }

    try {
      const response = await submitMutation.mutateAsync({
        url,
        language,
        include_timestamps: false,
      });

      setCurrentJobId(response.job_id);
      setShowResult(false);
    } catch (error) {
      console.error('Failed to submit transcription:', error);
    }
  };

  const handleReset = () => {
    setUrl('');
    setCurrentJobId(null);
    setShowResult(false);
    submitMutation.reset();
  };

  const isProcessing = currentJobId !== null && !showResult;
  const canSubmit = url && isValidUrl(url) && !isProcessing;

  return (
    <div className="space-y-6 animate-in slide-in-from-bottom-8 duration-700 delay-200 fill-mode-backwards">
      <Card className="glass-panel border-0 shadow-2xl relative overflow-hidden">
        {/* Decorative background glow */}
        <div className="absolute -top-20 -right-20 w-64 h-64 bg-primary/20 blur-[80px] rounded-full pointer-events-none" />

        <CardHeader className="relative z-10 pb-2">
          <CardTitle className="text-3xl font-bold text-white flex items-center gap-2">
            <span className="p-2 rounded-lg bg-primary/20 ring-1 ring-primary/50">
              ⚡
            </span>
            Transcribe Video
          </CardTitle>
          <CardDescription className="text-gray-400 text-lg">
            Paste a link from your favorite platform to get started
          </CardDescription>
        </CardHeader>
        <CardContent className="relative z-10 pt-6">
          <form onSubmit={handleSubmit} className="space-y-6">
            <div className="space-y-2">
              <label className="text-sm font-semibold text-gray-300 ml-1">Video URL</label>
              <div className="p-1 rounded-xl bg-gradient-to-r from-white/10 to-white/5 focus-within:from-primary/50 focus-within:to-secondary/50 transition-all duration-500">
                <URLInput
                  value={url}
                  onChange={setUrl}
                  disabled={isProcessing}
                />
              </div>
            </div>

            <div className="space-y-2">
              <label className="text-sm font-semibold text-gray-300 ml-1">Language</label>
              <div className="p-1 rounded-xl bg-gradient-to-r from-white/10 to-white/5 focus-within:from-primary/50 focus-within:to-secondary/50 transition-all duration-500">
                <LanguageSelector
                  value={language}
                  onChange={setLanguage}
                  disabled={isProcessing}
                />
              </div>
            </div>

            <div className="pt-4 flex gap-3">
              <Button
                type="submit"
                disabled={!canSubmit}
                className={`
                  flex-1 h-12 text-lg font-semibold relative overflow-hidden group
                  ${!canSubmit ? 'bg-gray-800 text-gray-500' : 'bg-gradient-to-r from-primary to-secondary hover:shadow-lg hover:shadow-primary/25'}
                  transition-all duration-300 border-0
                `}
              >
                {/* Button shine effect */}
                <div className="absolute inset-0 -translate-x-full group-hover:animate-[shimmer_1.5s_infinite] bg-gradient-to-r from-transparent via-white/20 to-transparent" />

                {submitMutation.isPending ? (
                  <>
                    <Loader2 className="h-5 w-5 mr-2 animate-spin" />
                    <span className="animate-pulse">Initializing...</span>
                  </>
                ) : (
                  <span className="relative z-10 flex items-center justify-center gap-2">
                    Transcribe Now
                    <span className="group-hover:translate-x-1 transition-transform">→</span>
                  </span>
                )}
              </Button>

              {(isProcessing || showResult) && (
                <Button
                  type="button"
                  variant="outline"
                  onClick={handleReset}
                  className="h-12 border-white/10 bg-white/5 text-gray-300 hover:bg-white/10 hover:text-white"
                >
                  New Transcription
                </Button>
              )}
            </div>
          </form>
        </CardContent>
      </Card>

      {statusData && !showResult && (
        <TranscriptionStatus status={statusData} />
      )}

      {showResult && resultData && (
        <TranscriptionResult result={resultData} />
      )}
    </div>
  );
}
