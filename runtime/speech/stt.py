"""Speech-to-Text using faster-whisper."""
from typing import Optional
import os


class SpeechToText:
    """Speech-to-Text transcription using faster-whisper."""
    
    def __init__(self, model_size: str = "distil-medium.en"):
        """
        Initialize STT with faster-whisper.
        
        Args:
            model_size: Whisper model size
                       Distilled models (faster, better accuracy):
                       - distil-small.en (recommended, English only)
                       - distil-medium.en (best quality, English only)
                       - distil-large-v2 (multilingual)
                       Standard models:
                       - tiny, base, small, medium, large
        """
        self.model_size = model_size
        self.model = None
        self._initialized = False
    
    def _lazy_init(self):
        """Lazy initialization of the model."""
        if self._initialized:
            return
        
        try:
            from faster_whisper import WhisperModel
            
            self.model = WhisperModel(
                self.model_size,
                device="cpu",
                compute_type="float16int8"
            )
            self._initialized = True
        except ImportError:
            raise ImportError(
                "faster-whisper not installed. "
                "Install with: pip install faster-whisper"
            )
    
    def transcribe_audio(self, audio_path: str) -> str:
        """
        Transcribe audio file to text.
        
        Args:
            audio_path: Path to audio file
            
        Returns:
            Transcribed text
        """
        self._lazy_init()
        
        if not os.path.exists(audio_path):
            return f"Error: Audio file not found: {audio_path}"
        
        try:
            segments, info = self.model.transcribe(
                audio_path,
                beam_size=5,
                language="en"
            )
            
            # Combine all segments
            text = " ".join([segment.text for segment in segments])
            return text.strip()
        
        except Exception as e:
            return f"Error transcribing audio: {str(e)}"
    
    def transcribe_audio_bytes(self, audio_bytes: bytes) -> str:
        """
        Transcribe audio from bytes.
        
        Args:
            audio_bytes: Audio data as bytes
            
        Returns:
            Transcribed text
        """
        import tempfile
        
        # Save to temporary file
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as temp_file:
            temp_file.write(audio_bytes)
            temp_path = temp_file.name
        
        try:
            result = self.transcribe_audio(temp_path)
            return result
        finally:
            # Clean up temp file
            if os.path.exists(temp_path):
                os.unlink(temp_path)


# Global instance
_stt_instance: Optional[SpeechToText] = None


def get_stt_instance() -> SpeechToText:
    """Get or create the global STT instance."""
    global _stt_instance
    if _stt_instance is None:
        _stt_instance = SpeechToText()
    return _stt_instance


def transcribe_audio(audio_path: str) -> str:
    """
    Convenience function to transcribe audio.
    
    Args:
        audio_path: Path to audio file
        
    Returns:
        Transcribed text
    """
    stt = get_stt_instance()
    return stt.transcribe_audio(audio_path)
