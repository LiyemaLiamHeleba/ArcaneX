import time
import cv2
import numpy as np
from tricks.base import Trick
from effects import smoothstep
from config import TRANSITION_SECONDS

class Vanish(Trick):
    def __init__(self):
        self.started = None
        self.finished = False
        self.mask = None
        self.background = None
        self.progress = 0.0

    def detect_trigger(self, frame, state):
        return (self.started is None and state.get('wave',False) and
                state.get('mask') is not None and state.get('background') is not None)

    def update(self, frame, state):
        now = state['now']
        if self.detect_trigger(frame, state):
            self.started = now
            self.mask = state['mask'].copy()
            self.background = state['background'].copy()
            state['events'].append('vanish')
        if self.started is not None:
            self.progress = smoothstep((now-self.started)/TRANSITION_SECONDS)
            if self.progress >= 1.0 and not self.finished:
                self.finished = True
                state['events'].append('complete')

    def render(self, frame):
        if self.started is None or self.mask is None:
            return frame
        if self.background.shape != frame.shape:
            return frame
        alpha = cv2.GaussianBlur(self.mask,(0,0),3).astype(np.float32)/255.0
        alpha *= self.progress
        # Blend only inside prop mask; scene outside it stays live.
        return cv2.addWeighted(frame,1,frame,0,0) if alpha.max()==0 else np.clip(
            frame.astype(np.float32)*(1-alpha[:,:,None]) +
            self.background.astype(np.float32)*alpha[:,:,None],0,255).astype(np.uint8)

    def reset(self):
        self.__init__()
