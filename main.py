from stepper_motor import StepperMotor
from machine import Pin
from time import ticks_ms, ticks_diff

running = False
previos_value = 0 
debounce_interval = 200


button = Pin(22,Pin.IN, Pin.PULL_DOWN)
rightmotor  = StepperMotor(pins = (0,1,2,3))
leftmotor = StepperMotor(pins = (4,5,6,7))


last_press = ticks_ms()
try:
    while True:
        
        current_value = button.value()
        if current_value == 1 and previos_value == 0 :
            current_time = ticks_ms()
            if ticks_diff(current_time , last_press) >= debounce_interval:
                running = not running
                last_press = current_time


                if running == True:
                    rightmotor.start()
                    leftmotor.start()
                else: 
                    rightmotor.stop()
                    leftmotor.stop()
        previos_value = current_value
        rightmotor.update()
        leftmotor.update()
finally:
    rightmotor.stop()
    leftmotor.stop()


    
        
        

    

