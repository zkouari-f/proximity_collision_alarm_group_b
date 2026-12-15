import time
from typing import Optional

try:
    import RPi.GPIO as GPIO
except (ImportError, RuntimeError):
    import mock.GPIO as GPIO

from proximity_collision_alarm_error import ProximityCollisionAlarmError


class ProximityCollisionAlarm:
    """Proximity warning system using an ultrasonic sensor, active buzzer, and pushbutton."""

    SOUND_SPEED_CM_S = 34300.0
    MIN_DISTANCE_CM = 2.0
    MAX_DISTANCE_CM = 400.0
    ALARM_THRESHOLD_CM = 20.0
    ECHO_TIMEOUT_S = 0.05

    def __init__(
        self,
        trigger_pin: int = 16,
        echo_pin: int = 18,
        buzzer_pin: int = 11,
        button_pin: int = 13,
    ) -> None:
        self.trigger_pin = trigger_pin
        self.echo_pin = echo_pin
        self.buzzer_pin = buzzer_pin
        self.button_pin = button_pin
        self.alarm_on: bool = False
        self.last_distance: Optional[float] = None

        GPIO.setmode(GPIO.BOARD)

        # Functional Block #1: Ultrasonic distance sensor setup
        GPIO.setup(self.trigger_pin, GPIO.OUT)
        GPIO.output(self.trigger_pin, GPIO.LOW)
        GPIO.setup(self.echo_pin, GPIO.IN)

        # Functional Block #2: Active buzzer setup (starts silent)
        GPIO.setup(self.buzzer_pin, GPIO.OUT)
        GPIO.output(self.buzzer_pin, GPIO.LOW)

        # Functional Block #4: Silence pushbutton setup (internal pull-down resistor)
        GPIO.setup(self.button_pin, GPIO.IN, pull_up_down=GPIO.PUD_DOWN)

    # Functional Block #1 – Measure Obstacle Distance
    def get_distance(self) -> float:
        """Measure the distance (in cm) to the nearest obstacle in [2.0, 400.0] cm."""
        GPIO.output(self.trigger_pin, GPIO.HIGH)
        time.sleep(0.00001)  # 10 us trigger pulse
        GPIO.output(self.trigger_pin, GPIO.LOW)

        deadline = time.time() + self.ECHO_TIMEOUT_S

        pulse_start = time.time()
        while GPIO.input(self.echo_pin) == GPIO.LOW:
            pulse_start = time.time()
            if pulse_start > deadline:
                raise ProximityCollisionAlarmError("Timed out waiting for echo start.")

        pulse_end = time.time()
        while GPIO.input(self.echo_pin) == GPIO.HIGH:
            pulse_end = time.time()
            if pulse_end > deadline:
                raise ProximityCollisionAlarmError("Timed out waiting for echo end.")

        pulse_duration = pulse_end - pulse_start
        distance = round((pulse_duration * self.SOUND_SPEED_CM_S) / 2.0, 2)

        if distance < self.MIN_DISTANCE_CM or distance > self.MAX_DISTANCE_CM:
            raise ProximityCollisionAlarmError(
                f"Measured distance {distance} cm is out of range "
                f"[{self.MIN_DISTANCE_CM}, {self.MAX_DISTANCE_CM}] cm."
            )

        return float(distance)

    # Functional Block #2 – Control the Alarm Buzzer
    def set_buzzer(self, state: bool) -> None:
        """Turn the alarm buzzer on (True) or off (False) and keep alarm_on in sync."""
        if not isinstance(state, bool):
            raise ProximityCollisionAlarmError("Buzzer state must be a boolean.")

        GPIO.output(self.buzzer_pin, GPIO.HIGH if state else GPIO.LOW)
        self.alarm_on = state

    # Functional Block #3 – Automatically Update the Collision Alarm
    def update_alarm(self) -> None:
        """Measure obstacle distance and update the alarm buzzer state."""
        distance = self.get_distance()
        self.last_distance = distance
        if distance < self.ALARM_THRESHOLD_CM:
            self.set_buzzer(True)
        else:
            self.set_buzzer(False)

    # Functional Block #4 – Silence the Collision Alarm
    def stop_alarm(self) -> None:
        """Silence the alarm buzzer if the pushbutton is pressed."""
        if GPIO.input(self.button_pin) == GPIO.HIGH:
            self.set_buzzer(False)

    # Functional Blocks #1 & #2 – Resource Cleanup
    def cleanup(self) -> None:
        """Silence the buzzer and release all GPIO resources."""
        self.set_buzzer(False)
        GPIO.cleanup()