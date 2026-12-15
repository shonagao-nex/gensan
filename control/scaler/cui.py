import RPi.GPIO as GPIO
import time
from threading import Lock

# BCM GPIOピンの設定
input_pin = 5

counter = 0
monitoring = False
counter_lock = Lock()


# GPIOの立ち上がりごとに呼び出される
def count_edge(channel):
    global counter
    with counter_lock:
        if monitoring:
            counter += 1


# 測定結果の表示
def display_result(count, elapsed_time, end=""):
    current = count / elapsed_time / 10 if elapsed_time > 0 else 0
    print(
        f"\rCount: {count} /0.1nQ, Time: {elapsed_time:.3f} s, "
        f"Current: {current:.3f} nQ/s  ",
        end=end,
        flush=True,
    )


def main():
    global counter, monitoring
    GPIO.setmode(GPIO.BCM)
    GPIO.setup(input_pin, GPIO.IN, pull_up_down=GPIO.PUD_DOWN)

    try:
        with counter_lock:
            counter = 0
            start_time = time.monotonic()
            monitoring = True
        try:
            GPIO.add_event_detect(input_pin, GPIO.RISING, callback=count_edge)
            print("Monitoring started... Press Ctrl+C to stop.")

            while True:
                with counter_lock:
                    count = counter
                    elapsed_time = time.monotonic() - start_time
                display_result(count, elapsed_time)
                time.sleep(0.2)
        except KeyboardInterrupt:
            with counter_lock:
                stop_time = time.monotonic()
                monitoring = False
                final_count = counter
            display_result(final_count, stop_time - start_time, end="\n")
            print("Monitoring stopped.")
    finally:
        GPIO.cleanup()


if __name__ == "__main__":
    main()
