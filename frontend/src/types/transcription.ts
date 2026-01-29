export type Platform = 'youtube' | 'instagram' | 'tiktok' | 'facebook' | 'unknown';

export type Language = 'auto' | 'en' | 'th';

export type JobStatus = 'queued' | 'processing' | 'completed' | 'failed';

export interface TranscriptionRequest {
  url: string;
  language: Language;
  include_timestamps?: boolean;
}

export interface TranscriptionResponse {
  job_id: string;
  status: JobStatus;
  message: string;
}

export interface JobStatusResponse {
  job_id: string;
  status: JobStatus;
  progress: number;
  message: string;
}

export interface TranscriptionResult {
  job_id: string;
  status: JobStatus;
  transcription?: string;
  detected_language?: string;
  duration?: number;
  platform?: Platform;
  error?: string;
}
