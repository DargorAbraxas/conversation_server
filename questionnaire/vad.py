import numpy as np
import torch
from silero_vad import load_silero_vad, get_speech_timestamps
model = load_silero_vad()

def check_sound(bytes_data):
    audio = bytearray(bytes_data)
    newsound = np.frombuffer(audio, dtype=np.int16)
    audio_float32 = Int2Float(newsound)
    timestamps = get_speech_timestamps(audio_float32, model)
    return timestamps


def Int2Float(sound):
    _sound = np.copy(sound)  #
    abs_max = np.abs(_sound).max()
    _sound = _sound.astype('float32')
    if abs_max > 0:
        _sound *= 1/abs_max
    audio_float32 = torch.from_numpy(_sound.squeeze())
    return audio_float32
