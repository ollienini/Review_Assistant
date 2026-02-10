import os
import sys
import threading
import queue
import time
import dashscope
import pyaudio
from dashscope.audio.asr import Recognition, RecognitionCallback, RecognitionResult
from dotenv import load_dotenv

# Load env to get API Key
load_dotenv(override=True)
dashscope.api_key = os.getenv('DASHSCOPE_API_KEY')

class VoiceRecorder:
    def __init__(self):
        self.lock = threading.Lock()
        self.mic = None # Revert: Initialize lazily
        self.stream = None
        self.recognition = None
        self.is_recording = False
        self.transcribed_text = [] # List to hold parts of the text
        self.error_message = None
        self._recording_thread = None

        # Audio Config
        self.sample_rate = 16000
        self.format_pcm = 'pcm'
        self.channels = 1
        self.block_size = 3200

    def start_recording(self, stream_callback=None):
        """Starts the recording in a background thread."""
        with self.lock:
            if self.is_recording:
                return {"status": "error", "message": "Already recording"}

            self.transcribed_text = []
            self.error_message = None
            self.is_recording = True
            self.stream_callback = stream_callback  # Store callback
            
            # Start background thread
            self._recording_thread = threading.Thread(target=self._run_recognition, daemon=True)
            self._recording_thread.start()
            
            return {"status": "success", "message": "Recognition started"}

    def stop_recording(self):
        """Stops the recording and returns the full text."""
        with self.lock:
            if not self.is_recording:
                 return {"status": "error", "message": "Not currently recording", "text": ""}
            
            print("Stopping recording...", flush=True)
            self.is_recording = False # Signal thread to stop
            self.stream_callback = None # Clear callback
            
            if self._recording_thread:
                # Wait for thread to finish
                self._recording_thread.join(timeout=5.0)
                if self._recording_thread.is_alive():
                     print("WARNING: Recording thread execution timed out!", flush=True)
                self._recording_thread = None

            full_text = "".join(self.transcribed_text)
            
            if self.error_message:
                 return {"status": "error", "message": self.error_message, "text": full_text}
                 
            return {"status": "success", "text": full_text}

    def _run_recognition(self):
        """Internal method to run the recognition loop."""
        print("Initializing Recognition...", flush=True)
        
        callback =  VoiceCallback(self)
        
        try:
            # Initialize PyAudio inside the thread (Lazy initialization)
            # We create a new instance each time to ensure clean state, 
            # or we could check if self.mic is None.
            # Given previous issues, re-initializing per session might be safer IF we ensure cleanup.
            print("Initializing PyAudio...", flush=True)
            if self.mic is None:
                self.mic = pyaudio.PyAudio()
                
            print("Opening Stream...", flush=True)
            self.stream = self.mic.open(
                format=pyaudio.paInt16,
                channels=self.channels,
                rate=self.sample_rate,
                input=True,
                frames_per_buffer=self.block_size
            )
            print("Stream opened.", flush=True)
            
            # Check if recording was stopped during initialization
            if not self.is_recording:
                print("Recording stopped during initialization. Aborting recognition.", flush=True)
                return

            self.recognition = Recognition(
                model='fun-asr-realtime',
                format=self.format_pcm,
                sample_rate=self.sample_rate,
                semantic_punctuation_enabled=True, # Enable punctuation for better result
                callback=callback
            )
            
            self.recognition.start()
            
            print("Recording loop started...", flush=True)
            frames_sent = 0
            while self.is_recording:
                if self.stream:
                    try:
                        data = self.stream.read(self.block_size, exception_on_overflow=False)
                        self.recognition.send_audio_frame(data)
                        frames_sent += 1
                    except OSError as e:
                        print(f"Error reading stream: {e}", flush=True)
                        break
                else:
                    break
            
            print(f"Recording loop finished. Sent {frames_sent} frames. Stopping recognition...", flush=True)
            self.recognition.stop()
            
        except Exception as e:
            print(f"Error in recognition loop: {e}", flush=True)
            self.error_message = str(e)
            self.is_recording = False
        finally:
             self._cleanup()

    def _cleanup(self):
        if self.stream:
            try:
                self.stream.stop_stream()
                self.stream.close()
            except Exception as e:
                print(f"Error closing stream: {e}", flush=True)
            finally:
                self.stream = None
        
        # Do not terminate self.mic here, keep it alive for next recording
        # This prevents crashes when multiple threads try to re-initialize PyAudio
        print("Cleanup done.", flush=True)

class VoiceCallback(RecognitionCallback):
    def __init__(self, recorder: VoiceRecorder):
        self.recorder = recorder

    def on_open(self) -> None:
        print('RecognitionCallback open.')

    def on_close(self) -> None:
        print('RecognitionCallback close.')

    def on_complete(self) -> None:
        print('RecognitionCallback completed.')

    def on_error(self, message) -> None:
        print('RecognitionCallback error: ', message)
        self.recorder.error_message = str(message)

    def on_event(self, result: RecognitionResult) -> None:
        sentence = result.get_sentence()
        if 'text' in sentence:
            print('Recognition text update: ', sentence['text'])
            # We only append satisfied sentences or handle the stream accumulation
            # For simplicity, we might just store the latest result if it's partial, 
            # but FunASR usually sends 'sentence_end' for finalized chunks.
            
            # Strategy: We Maintain a list of finalized sentences. 
            # Current partial sentence is handled differently if needed, but here we can just append.
            # However, `sentence['text']` in 'on_event' might be partial.
            
            if self.recorder.stream_callback:
                try:
                    self.recorder.stream_callback(sentence['text'])
                except Exception as e:
                    print(f"Callback error: {e}", flush=True)

            if RecognitionResult.is_sentence_end(sentence):
                 self.recorder.transcribed_text.append(sentence['text'])
                 print(f"Finalized Sentence: {sentence['text']}")
