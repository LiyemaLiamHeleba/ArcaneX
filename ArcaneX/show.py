from tricks.vanish import Vanish

class Show:
    def __init__(self):
        self.trick = Vanish()
        self.stage = 'VANISH'

    def update(self, frame, state):
        self.trick.update(frame,state)
        if self.trick.finished:
            self.stage = 'VANISH COMPLETE'

    def render(self, frame):
        return self.trick.render(frame)

    def reset(self):
        self.trick.reset()
        self.stage = 'VANISH'
