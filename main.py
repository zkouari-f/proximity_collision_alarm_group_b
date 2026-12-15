"""
Live execution script for ProximityCollisionAlarm on Raspberry Pi.
"""

import time

from proximity_collision_alarm import ProximityCollisionAlarm
from proximity_collision_alarm_error import ProximityCollisionAlarmError


def main():

    print("=== ProximityCollisionAlarm (Real Hardware Mode) ===")
    print("Press Ctrl+C to stop.\n")

    alarm = ProximityCollisionAlarm()

    try:
        while True:
            try:

                # Update distance measurement and alarm
                alarm.update_alarm()

                # Read distance
                distance = alarm.get_distance()

                # Read alarm status
                status = "ON" if alarm.alarm_on else "OFF"

                print(
                    f"Distance: {distance:.2f} cm | "
                    f"Alayrm status: {status}"
                )

                time.sleep(0.06)

            except ProximityCollisionAlarmError as e:
                print(f"[FAULT] {e}")
                time.sleep(0.3)

    except KeyboardInterrupt:
        print("\nShutting down ProximityCollisionAlarm...")

    finally:
        alarm.cleanup()


if __name__ == "__main__":
    main()