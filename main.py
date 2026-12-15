"""
Live execution script for ProximityCollisionAlarm.
"""

import time
from proximity_collision_alarm import ProximityCollisionAlarm
from proximity_collision_alarm_error import ProximityCollisionAlarmError


def main():

    print("=== Proximity Collision Alarm ===")
    print("Press Ctrl+C to stop.")

    alarm = ProximityCollisionAlarm()

    try:
        while True:
            try:
                # Update alarm based on distance
                alarm.update_alarm()

                # Stop buzzer if button is pressed
                alarm.stop_alarm()

                # Read alarm status
                status = "ON" if alarm.alarm_on else "OFF"

                print(f"Alarm status: {status}")

                time.sleep(0.06)

            except ProximityCollisionAlarmError as e:
                print(f"[FAULT] {e}")
                alarm.set_buzzer(False)
                time.sleep(0.3)

    except KeyboardInterrupt:
        print("\nStopping system...")

    finally:
        alarm.cleanup()


if __name__ == "__main__":
    main()