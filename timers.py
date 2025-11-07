class Timer:
    def __init__(self, duration, callback=None):
        self.duration = duration
        self.counter = duration
        self.running = True
        self.callback = callback

    def update(self, dt):
        if self.running:
            self.counter -= dt
            if self.counter <= 0:
                self.counter = self.duration
                if self.callback is not None:
                    self.callback()
                