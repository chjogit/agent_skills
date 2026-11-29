"""Reference processor, written the quick way: a warm saturator (drive, tone, output gain, 64-sample lookahead).
Python stand-in for a VST3 process() so the test bench can be shown end to end. Bugs are typical, not invented."""
import numpy as np
from scipy.signal import lfilter

LOOKAHEAD = 64


class Plugin:
    latency = 0                                   # BUG: the lookahead delays the signal by 64 samples, but 0 is reported

    def __init__(self, sr):
        self.sr = sr
        self.delay = np.zeros(LOOKAHEAD)

    def process(self, x, drive=2.0, gain=1.0, bypass=False):
        if bypass:
            return x.copy()                       # BUG: bypass skips the lookahead, so toggling it shifts the audio
        buf = np.concatenate([self.delay, x]); self.delay = buf[-LOOKAHEAD:]
        x = buf[:len(x)]
        y = np.tanh(drive * (x + 0.05))           # BUG: bias for "warmth" is never removed: DC, and silence is not silent
        a = 0.35                                  # BUG: fixed coefficient, so the tone changes with the sample rate
        y = lfilter([a], [1, a - 1], y)           # BUG: filter state starts from zero every block
        return y * gain                           # BUG: gain jumps once per block when automated (zipper noise)
