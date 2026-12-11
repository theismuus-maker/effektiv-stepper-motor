from machine import Pin, PWM
from time import sleep_us, ticks_diff, ticks_ms


SMALLEST_DELAY = 5
FULLSTEPS_PR_ROTATION = 200
ACCELERATION_STEP = 0.5
ACCELERATION_INTERVAL = 100


class StepperMotor:

    def __init__(self, pins=(0, 1, 2, 3),
                 sequence="full", current_step=0,
                 pwm=30, freq=18000, direction="forward",
                 delay=5, start_delay=20):

        self.pins = pins
        self.output_pins = []
        self.sequence = sequence
        self.current_step = current_step
        self.pwm = pwm / 100
        self.freq = freq
        self.delay = delay
        self.running = False
        self.start_delay = start_delay
        self.current_delay = self.start_delay
        self.last_acceleration_time = ticks_ms()

        # Kontroller rotationsretningen
        if direction == "forward":
            self.direction = 1
        elif direction == "backward":
            self.direction = -1
        else:
            raise ValueError("Choose a valid direction")

        # Initialisering af PWM-objekter
        for i in pins:
            output = PWM(Pin(i, Pin.OUT))
            output.freq(self.freq)
            output.duty_u16(0)
            self.output_pins.append(output)

        # Full-step-sekvens
        self.full_step = [
            [1, 1, 0, 0],
            [0, 1, 1, 0],
            [0, 0, 1, 1],
            [1, 0, 0, 1]
        ]

        if sequence == "full":
            self.sequence = self.full_step
        else:
            raise ValueError("Choose valid sequence")

    # Udfører ét step
    def apply_step(self):
        step = self.sequence[self.current_step]
        pwm_values = []

        for i in step:
            pwm_values.append(int(i * self.pwm * 65535))

        for i in range(len(step)):
            self.output_pins[i].duty_u16(pwm_values[i])

        self.current_step += self.direction
        self.current_step = (
            self.current_step % len(self.sequence)
        )

    # Stopper motoren og deaktiverer udgangene
    def stop(self):
        self.running = False

        for i in self.output_pins:
            i.duty_u16(0)

    # Indstiller delay i millisekunder
    def set_speed(self, delay):
        if delay < SMALLEST_DELAY:
            raise ValueError("Delay cannot be less than 5 ms")
        else:
            self.delay = delay

    # Omregner RPM til delay
    def set_rpm(self, rpm):
        if rpm <= 0:
            raise ValueError("RPM must be positive")
        else:
            minut = 60
            delay = minut / (FULLSTEPS_PR_ROTATION * rpm) * 1000
            self.set_speed(delay)

    # Tidsstyret acceleration
    def accelerate(self):
        current_time = ticks_ms()

        if ticks_diff(current_time, self.last_acceleration_time) >= ACCELERATION_INTERVAL:

            if self.current_delay > self.delay:

                self.current_delay -= ACCELERATION_STEP

                if self.current_delay < self.delay:
                    self.current_delay = self.delay

                self.last_acceleration_time = current_time

    # Kontinuerlig rotation
    def continues_rotation(self):
        try:
            self.current_delay = max(self.start_delay, self.delay)
            self.last_acceleration_time = ticks_ms()
            self.running = True

            while self.running:
                self.apply_step()
                sleep_us(int(self.current_delay * 1000))
                self.accelerate()

        finally:
            self.stop()