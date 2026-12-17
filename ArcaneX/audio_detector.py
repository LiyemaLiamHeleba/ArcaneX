import sounddevice as sd
import numpy as np
import time
import threading


class AudioSnapDetector:
    def __init__(self):
        self.last_snap = 0
        self.snap_detected = False
        self.threshold = 0.15
        self.cooldown = 0.5
        self.lock = threading.Lock()

        self.stream = sd.InputStream(
            samplerate=44100,
            channels=1,
            blocksize=512,
            callback=self.audio_callback
        )

        self.stream.start()

    def audio_callback(self, indata, frames, time_info, status):
        audio = indata[:, 0]
        volume = np.max(np.abs(audio))
        now = time.monotonic()

        with self.lock:
            if (
                volume > self.threshold
                and now - self.last_snap > self.cooldown
            ):
                self.snap_detected = True
                self.last_snap = now

    def check_snap(self):
        with self.lock:
            if self.snap_detected:
                self.snap_detected = False
                return True

        return False

    def close(self):
        self.stream.stop()
        self.stream.close()
