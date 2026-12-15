#!/usr/bin/env python3
"""Serve the scaler on port 8081 of the Raspberry Pi."""

from pathlib import Path
from threading import Lock
import time

from bottle import Bottle, abort, request, response, run, static_file


INPUT_PIN = 5  # BCM
PORT = 8081
VIEW_DIR = Path(__file__).resolve().parent / "views"


class Scaler:
    def __init__(self):
        self.lock = Lock()
        self.count = 0
        self.elapsed = 0.0
        self.started_at = None

    def count_edge(self, channel):
        with self.lock:
            if self.started_at is not None:
                self.count += 1

    def update(self, action=None):
        with self.lock:
            now = time.monotonic()
            if action == "start" and self.started_at is None:
                self.started_at = now
            elif action == "stop" and self.started_at is not None:
                self.elapsed += now - self.started_at
                self.started_at = None
            elif action == "reset":
                if self.started_at is not None:
                    abort(409, "Stop the scaler before resetting.")
                self.count = 0
                self.elapsed = 0.0

            running = self.started_at is not None
            elapsed = self.elapsed
            if running:
                elapsed += now - self.started_at
            return {
                "count": self.count,
                "elapsed": elapsed,
                "current": self.count / elapsed / 10 if elapsed > 0 else 0.0,
                "running": running,
            }


def create_app(scaler):
    app = Bottle()

    @app.get("/")
    def index():
        return static_file("counter_web.html", root=str(VIEW_DIR))

    @app.get("/api/status")
    def status():
        response.set_header("Cache-Control", "no-store")
        return scaler.update()

    @app.post("/api/<action>")
    def control(action):
        if action not in ("start", "stop", "reset"):
            abort(404)
        if request.content_type != "application/json":
            abort(415)
        response.set_header("Cache-Control", "no-store")
        return scaler.update(action)

    return app


def main():
    import RPi.GPIO as GPIO

    scaler = Scaler()
    GPIO.setmode(GPIO.BCM)
    try:
        GPIO.setup(INPUT_PIN, GPIO.IN, pull_up_down=GPIO.PUD_DOWN)
        GPIO.add_event_detect(INPUT_PIN, GPIO.RISING, callback=scaler.count_edge)
        run(app=create_app(scaler), host="0.0.0.0", port=PORT)
    finally:
        GPIO.cleanup()


if __name__ == "__main__":
    main()
