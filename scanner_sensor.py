from gpiozero import DistanceSensor
import time


class ScannerSensor:
    def __init__(self):
        self.sensor = DistanceSensor(
            echo=24,
            trigger=23,
            max_distance=2,
            queue_len=5
        )

        self.threshold_cm = 50
        self.departure_delay = 1.0
        self.arrival_delay = 0.3

        self.person_present = False
        self.detected_since = None
        self.clear_since = None

        self.scanned_ids = set()
        self.review_flagged = False

    def update(self):
        distance_cm = self.sensor.distance * 100
        now = time.monotonic()

        if distance_cm <= self.threshold_cm:
            self.clear_since = None

            if not self.person_present:
                if self.detected_since is None:
                    self.detected_since = now

                elif now - self.detected_since >= self.arrival_delay:
                    self.person_present = True
                    self.scanned_ids.clear()
                    self.review_flagged = False

        else:
            self.detected_since = None

            if self.person_present:
                if self.clear_since is None:
                    self.clear_since = now

                elif now - self.clear_since >= self.departure_delay:
                    self.person_present = False
                    self.clear_since = None
                    self.scanned_ids.clear()
                    self.review_flagged = False

        return self.person_present

    def register_scan(self, student_id):
        if not self.person_present:
            return False

        self.scanned_ids.add(student_id)

        if len(self.scanned_ids) >= 2 and not self.review_flagged:
            self.review_flagged = True
            return True

        return False

    def close(self):
        self.sensor.close()
    