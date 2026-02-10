
try:
    import pyaudio
    print(f"PyAudio imported. Version: {pyaudio.__version__}")
    p = pyaudio.PyAudio()
    print("PyAudio initialized.")
    count = p.get_device_count()
    print(f"Device count: {count}")
    p.terminate()
except Exception as e:
    print(f"Error: {e}")
