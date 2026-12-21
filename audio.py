import os
import sys
import math
import random
import struct
import wave
import ctypes

if getattr(sys, 'frozen', False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SFX_DIR = os.path.join(BASE_DIR, "sfx")
os.makedirs(SFX_DIR, exist_ok=True)
winmm = ctypes.windll.winmm

def create_wav_file(filename, freq_start, freq_end, duration, noise_mix=0.5, volume=0.85):
    filepath = os.path.abspath(os.path.join(SFX_DIR, filename))
    # Если ты сам положил свой hit.wav в папку sfx, он не перезапишется
    if os.path.exists(filepath):
        return filepath
    sample_rate = 22050
    num_samples = int(sample_rate * duration)
    with wave.open(filepath, 'wb') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        frames = bytearray()
        for i in range(num_samples):
            t = i / num_samples
            env = (1.0 - t) ** 1.5
            freq = freq_start + (freq_end - freq_start) * t
            tone = math.sin(2.0 * math.pi * freq * (i / sample_rate))
            noise = random.uniform(-1.0, 1.0)
            sample = ((1.0 - noise_mix) * tone + noise_mix * noise) * env * volume
            val = max(-32767, min(32767, int(sample * 32767)))
            frames.extend(struct.pack('<h', val))
        wf.writeframes(frames)
    return filepath

SOUND_FILES = {
    "hit": create_wav_file("hit.wav", 170, 40, 0.15, noise_mix=0.55, volume=0.9),
    "ko": create_wav_file("ko.wav", 480, 35, 0.65, noise_mix=0.6, volume=0.95),
}

sfx_counter = 0

def play_sfx(key):
    global sfx_counter
    sfx_counter = (sfx_counter + 1) % 12
    alias = f"snd_{sfx_counter}"
    path = SOUND_FILES[key]
    winmm.mciSendStringW(f"close {alias}", None, 0, None)
    winmm.mciSendStringW(f'open "{path}" type waveaudio alias {alias}', None, 0, None)
    winmm.mciSendStringW(f"play {alias}", None, 0, None)
