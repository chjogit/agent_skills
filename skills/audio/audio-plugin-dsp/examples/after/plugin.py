"""Reference processor, fixed: same warm saturator (drive, tone, output gain, 64-sample lookahead).
Python stand-in for a VST3 process() so the test bench can be shown end to end."""
import numpy as np
from scipy.signal import lfilter

LOOKAHEAD = 64
TONE_HZ = 8000.0
TINY = 1e-30                                       # below this, flush to zero (no subnormal floats in feedback)
DC_HZ = 5.0                                        # DC blocker corner: asymmetric saturation makes DC on any signal
SMOOTH_MS = 20.0                                   # parameter smoothing time


class Plugin:
    latency = LOOKAHEAD                            # reported to the host, which delays the other tracks to match

    def __init__(self, sr):
        self.sr = sr
        self.delay = np.zeros(LOOKAHEAD)
        self.a = 1 - np.exp(-2 * np.pi * TONE_HZ / sr) # coefficient from the sample rate: same tone at 44.1 and 96 kHz
        self.zi = np.zeros(1)                      # filter state carried across blocks
        r = np.exp(-2 * np.pi * DC_HZ / sr)
        self.dc = ([1, -1], [1, -r]); self.dc_zi = np.zeros(1)
        self.g = np.exp(-1 / (SMOOTH_MS / 1000 * sr)); self.g_zi = None

    def process(self, x, drive=2.0, gain=1.0, bypass=False):
        buf = np.concatenate([self.delay, x]); self.delay = buf[-LOOKAHEAD:]
        dry = buf[:len(x)]                         # bypass goes through the same delay, so latency never changes
        if bypass:
            return dry
        y = np.tanh(drive * (dry + 0.05)) - np.tanh(drive * 0.05)   # bias kept for the asymmetry, its DC removed
        y, self.zi = lfilter([self.a], [1, self.a - 1], y, zi=self.zi)
        y, self.dc_zi = lfilter(*self.dc, y, zi=self.dc_zi)
        self.zi[np.abs(self.zi) < TINY] = 0.0
        self.dc_zi[np.abs(self.dc_zi) < TINY] = 0.0
        if self.g_zi is None:
            self.g_zi = np.array([gain * self.g])                      # start at the first value, no fade-in
        smooth, self.g_zi = lfilter([1 - self.g], [1, -self.g], np.full(len(x), gain), zi=self.g_zi)  # one-pole glide per sample
        y = y * smooth
        y[np.abs(y) < TINY] = 0.0
        return y
