"""Tidsstyret linjefølger. Ét ikke-blokerende hovedloop til 2 motorer + 2 ADC'er.

Forudsætter den medfølgende stepper_motor.py, hvor sekvenserne allerede
indeholder duty_u16-HELTAL (0..65535), ikke flydende tal 0..1.
"""
from machine import Pin
from time import ticks_ms, ticks_us, ticks_diff, sleep_us
from stepper_motor import stepper_motor
from sensors import Sensors
import config as cfg


def select_sequence(motor):
    if cfg.STEP_MODE == "full":
        return motor.full_step_sequence
    if cfg.STEP_MODE == "half":
        return motor.half_step_sequence
    raise ValueError("STEP_MODE skal være 'full' eller 'half'")


if cfg.STEP_DELAY_US <= 0 or cfg.SENSOR_INTERVAL_US <= 0:
    raise ValueError("Intervaller skal være positive")
if cfg.TURN_SLOWDOWN < 1:
    raise ValueError("TURN_SLOWDOWN skal være mindst 1")
if cfg.BOTH_BLACK_ACTION not in ("straight", "stop"):
    raise ValueError("BOTH_BLACK_ACTION skal være 'straight' eller 'stop'")

left_motor = stepper_motor(cfg.LEFT_MOTOR_PINS, cfg.PWM_FREQUENCY, cfg.MOTOR_PWM)
right_motor = stepper_motor(cfg.RIGHT_MOTOR_PINS, cfg.PWM_FREQUENCY, cfg.MOTOR_PWM)
left_seq = select_sequence(left_motor)
right_seq = select_sequence(right_motor)
left_len = len(left_seq)
right_len = len(right_seq)
sensors = Sensors(cfg.LEFT_SENSOR_PIN, cfg.RIGHT_SENSOR_PIN,
                  cfg.SENSOR_THRESHOLD, cfg.BLACK_IS_LOW)
button = Pin(cfg.BUTTON_PIN, Pin.IN, Pin.PULL_DOWN)

# Trinpos. huskes, så motoren genoptager sekvensen efter stop.
left_pos = 0
right_pos = 0
running = False
left_active = False
right_active = False
left_interval = cfg.STEP_DELAY_US
right_interval = cfg.STEP_DELAY_US

now_us = ticks_us()
left_last = now_us
right_last = now_us
sensor_last = now_us
left_black = False
right_black = False

# Kontaktprel: skift kun tilstand efter stabilt signal
last_raw = button.value()
stable_button = last_raw
last_change = ticks_ms()
last_print = last_change

try:
    while True:
        now_ms = ticks_ms()
        raw = button.value()
        if raw != last_raw:
            last_raw = raw
            last_change = now_ms
        elif raw != stable_button and ticks_diff(now_ms, last_change) >= cfg.DEBOUNCE_MS:
            stable_button = raw
            if stable_button:  # Kun på stigende kant (0 -> 1)
                running = not running
                if not running:
                    left_motor.stop()
                    right_motor.stop()
                    left_active = False
                    right_active = False
                else:
                    # Nulstil tidsmålingen; ikke "indhent" gamle trin
                    t = ticks_us()
                    left_last = t
                    right_last = t

        if running:
            now_us = ticks_us()

            # Sensorer aflæses hver 2 ms, ikke i HVERT loop.
            if cfg.LINE_FOLLOW and ticks_diff(now_us, sensor_last) >= cfg.SENSOR_INTERVAL_US:
                sensor_last = now_us
                left_black, right_black = sensors.read_black()

            # Udregn korrektion kun ved aktiv linjefølgning.
            new_left_interval = cfg.STEP_DELAY_US
            new_right_interval = cfg.STEP_DELAY_US
            left_allowed = True
            right_allowed = True
            if cfg.LINE_FOLLOW:
                if left_black and not right_black:
                    new_left_interval *= cfg.TURN_SLOWDOWN
                elif right_black and not left_black:
                    new_right_interval *= cfg.TURN_SLOWDOWN
                elif left_black and right_black and cfg.BOTH_BLACK_ACTION == "stop":
                    left_allowed = False
                    right_allowed = False

            # Ved skift mellem ligeud / drej: behold fasesekvens og undgå
            # at udsætte næste trin med en hel ekstra periode unødigt.
            left_interval = new_left_interval
            right_interval = new_right_interval

            if left_allowed:
                if not left_active:
                    left_active = True
                    left_last = now_us
                elif ticks_diff(now_us, left_last) >= left_interval:
                    left_motor.set_step(left_seq[left_pos % left_len])
                    left_pos += cfg.LEFT_DIRECTION
                    left_last = now_us
            elif left_active:
                left_motor.stop()
                left_active = False

            if right_allowed:
                if not right_active:
                    right_active = True
                    right_last = now_us
                elif ticks_diff(now_us, right_last) >= right_interval:
                    right_motor.set_step(right_seq[right_pos % right_len])
                    right_pos += cfg.RIGHT_DIRECTION
                    right_last = now_us
            elif right_active:
                right_motor.stop()
                right_active = False

        # Print kun ved kalibrering: USB-output kan forsinke motortrin.
        if cfg.PRINT_SENSORS and ticks_diff(now_ms, last_print) >= cfg.PRINT_INTERVAL_MS:
            a, b = sensors.read()
            print("ADC V/H:", a, b, "sort:", sensors.is_black(a), sensors.is_black(b))
            last_print = now_ms

        # Kort pause; 0 = ingen frivillig søvn (mere CPU-belastning).
        if cfg.IDLE_US:
            sleep_us(cfg.IDLE_US)
finally:
    left_motor.stop()
    right_motor.stop()
