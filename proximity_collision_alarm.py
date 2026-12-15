import time

try:
    import RPi.GPIO as GPIO
except (ImportError, RuntimeError):
    import mock.GPIO as GPIO

from proximity_collision_alarm_error import ProximityCollisionAlarmError


class ProximityCollisionAlarm:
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

        GPIO.setmode(GPIO.BOARD)

        # Functional Block #1: Sensore a ultrasuoni
        GPIO.setup(self.trigger_pin, GPIO.OUT)
        GPIO.output(self.trigger_pin, GPIO.LOW)
        GPIO.setup(self.echo_pin, GPIO.IN)

        # Functional Block #2: Buzzer attivo (parte spento)
        GPIO.setup(self.buzzer_pin, GPIO.OUT)
        GPIO.output(self.buzzer_pin, GPIO.LOW)

        # Functional Block #4: Pulsante di silenziamento con pull-down interno
        GPIO.setup(self.button_pin, GPIO.IN, pull_up_down=GPIO.PUD_DOWN)

    # Functional Block #1 – Misura della distanza
    def get_distance(self) -> float:
        GPIO.output(self.trigger_pin, GPIO.HIGH)
        time.sleep(0.00001)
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
                f"Distance {distance} cm out of range [{self.MIN_DISTANCE_CM}, {self.MAX_DISTANCE_CM}] cm."
            )

        return float(distance)

    # Functional Block #2 – Controllo del buzzer
    def set_buzzer(self, state: bool) -> None:
        if not isinstance(state, bool):
            raise ProximityCollisionAlarmError("Buzzer state must be a boolean.")

        GPIO.output(self.buzzer_pin, GPIO.HIGH if state else GPIO.LOW)
        self.alarm_on = state

    # Functional Block #3 – Aggiornamento automatico dell'allarme
    def update_alarm(self) -> None:
        distance = self.get_distance()
        if distance < self.ALARM_THRESHOLD_CM:
            self.set_buzzer(True)
        else:
            self.set_buzzer(False)

    # Functional Block #4 – Silenziamento tramite pulsante
    def stop_alarm(self) -> None:
        if GPIO.input(self.button_pin) == GPIO.HIGH:
            self.set_buzzer(False)

    # Rilascio risorse GPIO
    def cleanup(self) -> None:
        self.set_buzzer(False)
        GPIO.cleanup()