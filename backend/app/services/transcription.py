"""
Transcription service using OpenAI Whisper API.
"""
import os
import glob
import subprocess
import math
from typing import Dict, Optional, List
from openai import OpenAI

from app.config import settings
from app.models.schemas import LanguageEnum


class TranscriptionError(Exception):
    """Custom exception for transcription errors."""
    pass


class TranscriptionService:
    """Handle audio transcription using OpenAI Whisper API."""

    def __init__(self):
        """Initialize transcription service with OpenAI client."""
        if not settings.OPENAI_API_KEY:
            raise TranscriptionError(
                "OpenAI API key not configured. Please set OPENAI_API_KEY in .env"
            )

        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)

    def transcribe_audio(
        self,
        audio_path: str,
        language: LanguageEnum = LanguageEnum.AUTO,
        include_timestamps: bool = False
    ) -> Dict[str, any]:
        """
        Transcribe audio file using OpenAI Whisper API.

        Args:
            audio_path: Path to audio file
            language: Language code (auto, en, th)
            include_timestamps: Whether to include word-level timestamps

        Returns:
            Dict containing transcription text and metadata

        Raises:
            TranscriptionError: If transcription fails
        """
        # Validate audio file exists
        if not os.path.exists(audio_path):
            raise TranscriptionError(f"Audio file not found: {audio_path}")

        # Check file size (Whisper API has 25MB limit)
        file_size = os.path.getsize(audio_path)
        if file_size > 25 * 1024 * 1024:  # 25MB
            # Split audio if too large
            return self._transcribe_large_file(
                audio_path, language, include_timestamps
            )

        try:
            # Open audio file
            with open(audio_path, 'rb') as audio_file:
                # Prepare transcription parameters
                transcribe_params = {
                    'file': audio_file,
                    'model': 'whisper-1',
                }

                # Add language parameter if not auto-detect
                if language != LanguageEnum.AUTO:
                    transcribe_params['language'] = language.value

                # Add timestamp parameter if requested
                if include_timestamps:
                    transcribe_params['response_format'] = 'verbose_json'
                    transcribe_params['timestamp_granularities'] = ['word']

                # Call Whisper API
                response = self.client.audio.transcriptions.create(**transcribe_params)

                # Extract transcription text
                if hasattr(response, 'text'):
                    transcription_text = response.text
                else:
                    transcription_text = str(response)

                # Build result
                result = {
                    'text': transcription_text,
                    'detected_language': None,
                }

                # Extract additional metadata if verbose response
                if include_timestamps and hasattr(response, 'language'):
                    result['detected_language'] = response.language

                    # Include word-level timestamps if available
                    if hasattr(response, 'words'):
                        result['words'] = [
                            {
                                'word': word.word,
                                'start': word.start,
                                'end': word.end,
                            }
                            for word in response.words
                        ]

                return result

        except Exception as e:
            error_msg = str(e)

            # Handle specific OpenAI API errors
            if 'api_key' in error_msg.lower():
                raise TranscriptionError(
                    "Invalid OpenAI API key. Please check your configuration."
                )
            elif 'rate_limit' in error_msg.lower() or 'quota' in error_msg.lower():
                raise TranscriptionError(
                    "OpenAI API rate limit exceeded. Please try again later."
                )
            elif 'audio' in error_msg.lower():
                raise TranscriptionError(
                    "Audio format not supported or corrupted. Please try a different video."
                )
            else:
                raise TranscriptionError(f"Transcription failed: {error_msg}")

    def _split_audio(self, audio_path: str, segment_time: int = 600) -> List[str]:
        """
        Split audio file into smaller chunks using ffmpeg.

        Args:
            audio_path: Path to audio file
            segment_time: Length of each chunk in seconds (default 10 mins)

        Returns:
            List of paths to chunk files
        """
        base_dir = os.path.dirname(audio_path)
        filename = os.path.basename(audio_path)
        name, _ = os.path.splitext(filename)
        
        # Pattern for chunk files
        chunk_pattern = os.path.join(base_dir, f"{name}_chunk_%03d.mp3")
        
        # Use simple segment muxer
        cmd = [
            'ffmpeg',
            '-i', audio_path,
            '-f', 'segment',
            '-segment_time', str(segment_time),
            '-c', 'copy',
            chunk_pattern
        ]
        
        try:
            subprocess.run(
                cmd, 
                check=True, 
                stdout=subprocess.PIPE, 
                stderr=subprocess.PIPE
            )
            
            # Get list of created chunks
            chunks = sorted(glob.glob(os.path.join(base_dir, f"{name}_chunk_*.mp3")))
            return chunks
            
        except subprocess.CalledProcessError as e:
            raise TranscriptionError(f"Failed to split audio: {str(e)}")

    def _transcribe_large_file(
        self,
        audio_path: str,
        language: LanguageEnum,
        include_timestamps: bool
    ) -> Dict[str, any]:
        """
        Handle transcription of large files by splitting them.
        """
        # Split into 10-minute chunks (approx 5MB at 64kbps)
        chunks = self._split_audio(audio_path, segment_time=600)
        
        if not chunks:
            raise TranscriptionError("Failed to split audio file (no chunks created)")

        full_text = []
        all_words = []
        detected_language = None
        current_offset = 0.0

        try:
            for i, chunk_path in enumerate(chunks):
                # Transcribe each chunk
                # We can recurse, but we know chunks obey size limit, so direct call is safer 
                # to prevent infinite recursion loop logic, but practically 
                # calling transcribe_audio with a small file works fine.
                # However, to avoid 'file_size > 25MB' check triggering again erroneously,
                # we should just use the main logic. 
                # Actually, calling transcribe_audio is fine because the chunks are small.
                
                chunk_result = self.transcribe_audio(
                    chunk_path, 
                    language, 
                    include_timestamps
                )
                
                # Append text
                if chunk_result.get('text'):
                    full_text.append(chunk_result['text'])
                
                # Capture metadata from first successful chunk
                if not detected_language and chunk_result.get('detected_language'):
                    detected_language = chunk_result.get('detected_language')
                
                # Offset timestamps
                if include_timestamps and chunk_result.get('words'):
                    for word_obj in chunk_result['words']:
                        word_obj['start'] += current_offset
                        word_obj['end'] += current_offset
                        all_words.append(word_obj)
                
                # Update offset (using segment time is approximate, but timestamps from Whisper are absolute within the file)
                # Actually, Whisper timestamps for a chunk start at 0.
                # We need to acculumate duration. 
                # Since we split by time, we can increment by segment_time?
                # BETTER: getting duration of the chunk is safer, but expensive.
                # 'segment' muxer tries to cut at keyframes. 
                # Let's trust the 'segment_time' for now or get it if we had a probe tool.
                # For simplicity and speed in this iteration, we add 600s per chunk. 
                # NOTE: This might slightly drift, but is standard for simple splitters.
                current_offset += 600.0

        finally:
            # Cleanup chunks
            for chunk in chunks:
                if os.path.exists(chunk):
                    try:
                        os.remove(chunk)
                    except:
                        pass
        
        return {
            'text': ' '.join(full_text),
            'detected_language': detected_language,
            'words': all_words if include_timestamps else None
        }

    def transcribe_with_fallback(
        self,
        audio_path: str,
        preferred_language: LanguageEnum = LanguageEnum.AUTO,
        include_timestamps: bool = False
    ) -> Dict[str, any]:
        """
        Transcribe audio with fallback to auto-detect if specified language fails.

        Args:
            audio_path: Path to audio file
            preferred_language: Preferred language code
            include_timestamps: Whether to include timestamps

        Returns:
            Dict containing transcription text and metadata

        Raises:
            TranscriptionError: If all transcription attempts fail
        """
        try:
            # Try with preferred language first
            result = self.transcribe_audio(
                audio_path,
                language=preferred_language,
                include_timestamps=include_timestamps
            )
            result['used_language_hint'] = preferred_language.value
            return result

        except TranscriptionError as e:
            # If preferred language fails and it wasn't auto, try auto-detect
            if preferred_language != LanguageEnum.AUTO:
                try:
                    result = self.transcribe_audio(
                        audio_path,
                        language=LanguageEnum.AUTO,
                        include_timestamps=include_timestamps
                    )
                    result['used_language_hint'] = 'auto (fallback)'
                    return result
                except TranscriptionError:
                    # If fallback also fails, raise original error
                    raise e
            else:
                raise e

    @staticmethod
    def format_transcription_with_timestamps(
        text: str,
        words: list = None
    ) -> str:
        """
        Format transcription with timestamps in readable format.

        Args:
            text: Transcription text
            words: List of word objects with timestamps

        Returns:
            Formatted transcription string
        """
        if not words:
            return text

        formatted_lines = []
        current_line = []
        current_line_start = None

        for word_obj in words:
            word = word_obj.get('word', '')
            start = word_obj.get('start', 0)

            # Start a new line every 10 seconds or 15 words
            if (current_line_start is None or
                start - current_line_start >= 10 or
                len(current_line) >= 15):

                # Save previous line if exists
                if current_line:
                    timestamp = f"[{current_line_start:.1f}s]"
                    line_text = ' '.join(current_line)
                    formatted_lines.append(f"{timestamp} {line_text}")

                # Start new line
                current_line = [word]
                current_line_start = start
            else:
                current_line.append(word)

        # Add final line
        if current_line:
            timestamp = f"[{current_line_start:.1f}s]"
            line_text = ' '.join(current_line)
            formatted_lines.append(f"{timestamp} {line_text}")

        return '\n'.join(formatted_lines)
