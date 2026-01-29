import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { transcriptionApi } from '@/lib/api-client';
import { TranscriptionRequest } from '@/types/transcription';

export function useSubmitTranscription() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (request: TranscriptionRequest) =>
      transcriptionApi.submitTranscription(request),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['transcriptions'] });
    },
  });
}

export function useJobStatus(jobId: string | null, enabled: boolean = true) {
  return useQuery({
    queryKey: ['job-status', jobId],
    queryFn: () => transcriptionApi.getJobStatus(jobId!),
    enabled: enabled && !!jobId,
    refetchInterval: (query) => {
      const data = query.state.data as any; // Cast to access transcription status
      const status = data?.status;
      if (status === 'processing' || status === 'queued') {
        return 2000;
      }
      return false;
    },
    retry: false,
    staleTime: 0,
    refetchOnWindowFocus: true,
  });
}

export function useJobResult(jobId: string | null, enabled: boolean = false) {
  return useQuery({
    queryKey: ['job-result', jobId],
    queryFn: () => transcriptionApi.getJobResult(jobId!),
    enabled: enabled && !!jobId,
    retry: false,
    staleTime: 0,
  });
}
