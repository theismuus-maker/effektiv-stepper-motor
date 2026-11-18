"""Valgfri hurtigere erstatning for stepper_motor.py.

Samme klassenavn og basis-API som tidligere. PWM-duty konverteres til heltal
én gang under oprettelsen, ikke for hver motorfase.
"""
from machine import Pin, PWM
from time import sleep


class stepper_motor:
    def __init__(self, pins=(0, 1, 2, 3), freq=18000, pwm=0.15):
        if len(pins) != 4:
            raise ValueError("En motor skal bruge præcis fire GPIO-pins")
        if not 0 <= pwm <= 1:
            raise ValueError("pwm skal være mellem 0 og 1")
        self.pins = pins
        self.freq = freq
        self.pwm = pwm
        self.outputs = []
        for pin in pins:
            out = PWM(Pin(pin, Pin.OUT))
            out.freq(freq)
            out.duty_u16(0)
            self.outputs.append(out)

        # Gem sekvenser som 16-bit PWM-tal; ingen flydende gange i hvert trin.
        duty = int(pwm * 65535)
        self.full_step_sequence = (
            (duty, duty, 0, 0), (0, duty, duty, 0),
            (0, 0, duty, duty), (duty, 0, 0, duty),
        )
        self.half_step_sequence = (
            (duty, 0, 0, 0), (duty, duty, 0, 0),
            (0, duty, 0, 0), (0, duty, duty, 0),
            (0, 0, duty, 0), (0, 0, duty, duty),
            (0, 0, 0, duty), (duty, 0, 0, duty),
        )

    def set_step(self, step):
        """step er fire FORUDKONVERTEREDE 16-bit PWM-tal."""
        out = self.outputs
        out[0].duty_u16(step[0])
        out[1].duty_u16(step[1])
        out[2].duty_u16(step[2])
        out[3].duty_u16(step[3])

    def stop(self):
        out = self.outputs
        out[0].duty_u16(0)
        out[1].duty_u16(0)
        out[2].duty_u16(0)
        out[3].duty_u16(0)

    def rotate(self, steps, delay, mode="full"):
        """Valgfri blokkerende testfunktion; BRUG IKKE i main's knap-loop."""
        if mode == "full":
            seq = self.full_step_sequence
        elif mode == "half":
            seq = self.half_step_sequence
        else:
            raise ValueError("mode skal være full eller half")
        direction = 1 if steps >= 0 else -1
        pos = 0
        try:
            for _ in range(abs(steps)):
                self.set_step(seq[pos % len(seq)])
                pos += direction
                sleep(delay)
        finally:
            self.stop()
