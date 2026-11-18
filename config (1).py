"""Ændr robotindstillinger HER. GPIO-numrene er eksempler: tjek ledningerne!"""

# 4 styreindgange til hver motor-driver. Motorer må IKKE drives direkte fra Pico.
LEFT_MOTOR_PINS = (0, 1, 2, 3)
RIGHT_MOTOR_PINS = (4, 5, 6, 7)
PWM_FREQUENCY = 18_000       # PWM-frekvens (Hz), IKKE stephastighed
MOTOR_PWM = 0.15             # Duty-cycle, 0.0..1.0; øg kun inden for driverens grænser
STEP_MODE = "half"          # "full" (4 faser) eller "half" (8 faser)
STEP_DELAY_US = 8_000        # Mikrosekunder mellem motortrin ved ligeud (8000 = 8 ms)
TURN_SLOWDOWN = 3            # Trininterval på indvendigt hjul ganges med dette
LEFT_DIRECTION = 1          # Vend til -1, hvis hjul kører forkert
RIGHT_DIRECTION = -1

BUTTON_PIN = 15
DEBOUNCE_MS = 40             # Knapværdi skal være stabil, før tryk registreres

# QRD1114 med passende LED-modstand og fototransistorens spændingsdeler
LEFT_SENSOR_PIN = 26        # ADC0
RIGHT_SENSOR_PIN = 27       # ADC1
SENSOR_THRESHOLD = 33_000  # Kalibreres på SORT og HVID ved faktisk sensorhøjde
BLACK_IS_LOW = True         # Vend hvis sort giver større ADC-værdi
SENSOR_INTERVAL_US = 2_000  # Aflæs højst hver 2 ms (500 Hz)

LINE_FOLLOW = True
BOTH_BLACK_ACTION = "straight"  # "straight" / "stop"
PRINT_SENSORS = False       # True til kalibrering; False for hurtigst drift
PRINT_INTERVAL_MS = 500
IDLE_US = 50                # Kort CPU-pause. Sæt til 0 for lavest software-latens
