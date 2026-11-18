"""To analoge QRD1114-reflekssensorer. Ingen print i hot path."""
from machine import ADC, Pin

class Sensors:
    def __init__(self, left_pin, right_pin, threshold=33_000, black_is_low=True):
        self.left = ADC(Pin(left_pin))
        self.right = ADC(Pin(right_pin))
        self.threshold = threshold
        self.black_is_low = black_is_low

    def read(self):
        """Rå ADC-tal 0..65535 til kalibrering."""
        return self.left.read_u16(), self.right.read_u16()

    def is_black(self, value):
        return value < self.threshold if self.black_is_low else value > self.threshold

    def read_black(self):
        """Aflæs begge sensorer én gang og omregn til True/False."""
        a, b = self.read()
        if self.black_is_low:
            return a < self.threshold, b < self.threshold
        return a > self.threshold, b > self.threshold
