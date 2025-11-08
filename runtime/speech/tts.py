"""Text-to-Speech using piper."""
import subprocess
import os
from typing import Optional
import tempfile


class TextToSpeech:
    """Text-to-Speech synthesis using piper."""
    
    def __init__(self, voice_model: Optional[str] = None):
        """
        Initialize TTS with piper.
        
        Args:
            voice_model: Path to piper voice model (optional)
        """
        # Use default voice model if not specified
        if voice_model is None:
            default_model = os.path.expanduser("~/.local/share/piper/voices/en_US-lessac-medium.onnx")
            if os.path.exists(default_model):
                voice_model = default_model
        
        self.voice_model = voice_model
        self.piper_path = self._find_piper()
    
    def _find_piper(self) -> Optional[str]:
        """Find piper executable."""
        # Check common locations
        locations = [
            "/usr/local/bin/piper",
            "/usr/bin/piper",
            os.path.expanduser("~/.local/bin/piper"),
            "piper"
        ]
        
        for location in locations:
            if os.path.exists(location) or subprocess.run(
                ["which", location],
                capture_output=True
            ).returncode == 0:
                return location
        
        return None
    
    def speak_text(self, text: str, output_file: Optional[str] = None) -> str:
        """
        Convert text to speech.
        
        Args:
            text: Text to speak
            output_file: Optional output audio file path
            
        Returns:
            Status message
        """
        if not self.piper_path:
            return "Error: Piper TTS not found. Install from https://github.com/rhasspy/piper"
        
        try:
            # Create temp file if no output specified
            if output_file is None:
                temp_file = tempfile.NamedTemporaryFile(
                    suffix=".wav",
                    delete=False
                )
                output_file = temp_file.name
                temp_file.close()
            
            # Build command
            cmd = [self.piper_path]
            
            if self.voice_model:
                cmd.extend(["--model", self.voice_model])
            
            cmd.extend(["--output_file", output_file])
            
            # Run piper
            process = subprocess.Popen(
                cmd,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            stdout, stderr = process.communicate(input=text)
            
            if process.returncode != 0:
                return f"Error: {stderr}"
            
            # Play the audio
            self._play_audio(output_file)
            
            return f"Speech synthesized and played"
        
        except Exception as e:
            return f"Error in TTS: {str(e)}"
    
    def _play_audio(self, audio_file: str):
        """Play audio file using available player."""
        players = ["aplay", "paplay", "ffplay", "mpg123"]
        
        for player in players:
            if subprocess.run(
                ["which", player],
                capture_output=True
            ).returncode == 0:
                subprocess.Popen(
                    [player, audio_file],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL
                )
                return
        
        print(f"Warning: No audio player found. Audio saved to {audio_file}")


# Global instance
_tts_instance: Optional[TextToSpeech] = None


def get_tts_instance() -> TextToSpeech:
    """Get or create the global TTS instance."""
    global _tts_instance
    if _tts_instance is None:
        _tts_instance = TextToSpeech()
    return _tts_instance


def speak_text(text: str) -> str:
    """
    Convenience function to speak text.
    
    Args:
        text: Text to speak
        
    Returns:
        Status message
    """
    tts = get_tts_instance()
    return tts.speak_text(text)
