"use client";

import { useState } from 'react';
import { Input } from '@/components/ui/input';
import { detectPlatform, getPlatformName, getPlatformIcon } from '@/lib/validators';
import { Platform } from '@/types/transcription';

interface URLInputProps {
  value: string;
  onChange: (value: string) => void;
  disabled?: boolean;
}

export function URLInput({ value, onChange, disabled }: URLInputProps) {
  const [platform, setPlatform] = useState<Platform>('unknown');

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const newValue = e.target.value;
    onChange(newValue);
    setPlatform(detectPlatform(newValue));
  };

  return (
    <div className="space-y-2">
      <div className="flex items-center gap-2">
        <Input
          type="url"
          placeholder="Paste video URL from YouTube, Instagram, TikTok, or Facebook..."
          value={value}
          onChange={handleChange}
          disabled={disabled}
          className="flex-1 text-base"
        />
      </div>
      {value && platform !== 'unknown' && (
        <div className="flex items-center gap-2 text-sm font-semibold text-green-700 bg-green-50 px-3 py-2 rounded-md border border-green-200">
          <span>{getPlatformIcon(platform)}</span>
          <span>Detected: {getPlatformName(platform)}</span>
        </div>
      )}
      {value && platform === 'unknown' && (
        <div className="text-sm font-semibold text-red-700 bg-red-50 px-3 py-2 rounded-md border border-red-200">
          ⚠️ Please enter a valid URL from YouTube, Instagram, TikTok, or Facebook
        </div>
      )}
    </div>
  );
}
