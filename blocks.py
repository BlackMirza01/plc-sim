from dataclasses import dataclass


@dataclass
class TON:
    """On-delay timer: q turns on after the input has been on for `preset` seconds."""

    preset: float
    started_at: float | None = None
    q: bool = False

    def update(self, signal, now):
        if not signal:
            self.started_at = None
            self.q = False
        else:
            if self.started_at is None:
                self.started_at = now
            self.q = now - self.started_at >= self.preset
        return self.q


@dataclass
class R_TRIG:
    """Rising edge: q is on for one scan when the input goes from off to on."""

    last: bool = False
    q: bool = False

    def update(self, signal):
        self.q = signal and not self.last
        self.last = signal
        return self.q


@dataclass
class CTU:
    """Up counter: cv counts rising edges, q turns on when cv reaches pv."""

    pv: int
    cv: int = 0
    q: bool = False

    def __post_init__(self):
        self.edge = R_TRIG()

    def update(self, signal, reset):
        rising = self.edge.update(signal)
        if reset:
            self.cv = 0
        elif rising:
            self.cv += 1
        self.q = self.cv >= self.pv
        return self.q
