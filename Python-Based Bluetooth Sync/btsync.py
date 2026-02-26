import pyaudiowpatch as pyaudio
import numpy as np
from scipy import signal
import threading
import queue
import time

# --- CONFIGURATION (needs part of the name of the headphone) ---
HP1_NAME = "Buds F1 Ultra" 
HP2_NAME = "Airdopes"
# ----------------------

p = pyaudio.PyAudio()
loopback = p.get_default_wasapi_loopback()
in_rate = int(loopback["defaultSampleRate"])

def find_dev(name):
    for i in range(p.get_device_count()):
        info = p.get_device_info_by_index(i)
        if name.lower() in info["name"].lower() and info["hostApi"] == loopback["hostApi"]:
            return info
    return None

hp1, hp2 = find_dev(HP1_NAME), find_dev(HP2_NAME)
q1, q2 = queue.Queue(maxsize=30), queue.Queue(maxsize=30)

def output_thread(dev_info, data_queue):
    target_rate = int(dev_info["defaultSampleRate"])
    stream = p.open(format=pyaudio.paInt16, channels=dev_info["maxOutputChannels"],
                    rate=target_rate, output=True,
                    output_device_index=dev_info["index"])
    
    print(f"Started thread for {dev_info['name']} at {target_rate}Hz")

    while True:
        raw_data = data_queue.get()
        if raw_data is None: break
        
        # --- RESAMPLING ---
        if in_rate != target_rate:
            # Convert bytes to float for math
            audio_np = np.frombuffer(raw_data, dtype=np.int16).astype(np.float32)
            # Calculate how many samples we need (e.g., 1024 * (44100/48000))
            num_samples = int(len(audio_np) * target_rate / in_rate)
            resampled = signal.resample(audio_np, num_samples).astype(np.int16)
            stream.write(resampled.tobytes())
        else:
            # No resampling needed, write directly
            stream.write(raw_data)

    stream.stop_stream(); stream.close()

def input_callback(in_data, frame_count, time_info, status):
    try:
        q1.put_nowait(in_data)
        q2.put_nowait(in_data)
    except queue.Full: pass
    return (None, pyaudio.paContinue)

# Launch Threads
t1 = threading.Thread(target=output_thread, args=(hp1, q1), daemon=True)
t2 = threading.Thread(target=output_thread, args=(hp2, q2), daemon=True)
t1.start(); t2.start()

stream_in = p.open(format=pyaudio.paInt16, channels=loopback["maxInputChannels"],
                   rate=in_rate, input=True,
                   input_device_index=loopback["index"], stream_callback=input_callback)

print("\nStreaming...")
try:
    while True: time.sleep(0.1)
except KeyboardInterrupt:
    print("Stopping...")
finally:
    stream_in.stop_stream(); p.terminate()
