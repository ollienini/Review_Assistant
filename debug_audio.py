
import pyaudio
import wave
import sys

def list_devices():
    p = pyaudio.PyAudio()
    info = p.get_host_api_info_by_index(0)
    numdevices = info.get('deviceCount')
    
    input_devices = []
    print("\n--- Available Audio Input Devices ---")
    for i in range(0, numdevices):
        if (p.get_device_info_by_host_api_device_index(0, i).get('maxInputChannels')) > 0:
            dev_name = p.get_device_info_by_host_api_device_index(0, i).get('name')
            print(f"ID {i}: {dev_name}")
            input_devices.append(i)
    
    if not input_devices:
        print("No input devices found!")
        sys.exit(1)
        
    p.terminate()
    return input_devices

def record_audio(device_index=None):
    CHUNK = 1024
    FORMAT = pyaudio.paInt16
    CHANNELS = 1
    RATE = 16000
    RECORD_SECONDS = 5
    WAVE_OUTPUT_FILENAME = "debug_output.wav"

    p = pyaudio.PyAudio()

    try:
        if device_index is None:
            # Use default
            stream = p.open(format=FORMAT,
                            channels=CHANNELS,
                            rate=RATE,
                            input=True,
                            frames_per_buffer=CHUNK)
            print("\nRecording using DEFAULT device...")
        else:
            stream = p.open(format=FORMAT,
                            channels=CHANNELS,
                            rate=RATE,
                            input=True,
                            input_device_index=device_index,
                            frames_per_buffer=CHUNK)
            print(f"\nRecording using device ID {device_index}...")

        print(f"Please speak into the microphone for {RECORD_SECONDS} seconds...")

        frames = []

        for i in range(0, int(RATE / CHUNK * RECORD_SECONDS)):
            data = stream.read(CHUNK)
            frames.append(data)

        print("Recording finished.")

        stream.stop_stream()
        stream.close()
        p.terminate()

        wf = wave.open(WAVE_OUTPUT_FILENAME, 'wb')
        wf.setnchannels(CHANNELS)
        wf.setsampwidth(p.get_sample_size(FORMAT))
        wf.setframerate(RATE)
        wf.writeframes(b''.join(frames))
        wf.close()
        
        print(f"Saved recording to {WAVE_OUTPUT_FILENAME}")
        print("Please play this file to verify if audio was captured.")
        
    except Exception as e:
        print(f"Error recording audio: {e}")

if __name__ == "__main__":
    devices = list_devices()
    if devices:
        # Try recording with the default device first
        record_audio()
