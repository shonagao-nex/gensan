#!/usr/bin/env python3

import argparse
from datetime import datetime, timedelta
from math import isfinite
from pathlib import Path

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
from matplotlib.widgets import RadioButtons


TIME_RANGES = {
    "20 min": timedelta(minutes=20),
    "1 hour": timedelta(hours=1),
    "4 hours": timedelta(hours=4),
    "24 hours": timedelta(hours=24),
    "All": None,
}
UPDATE_INTERVAL_MS = 5000


def read_log(path):
    times = []
    pressures = []
    with path.open() as log:
        for line in log:
            fields = line.split()
            if len(fields) < 3:
                continue

            try:
                timestamp = datetime.strptime(" ".join(fields[:2]), "%Y/%m/%d %H:%M:%S")
                pressure = float(fields[2])
            except ValueError:
                continue

            if isfinite(pressure) and pressure > 0:
                times.append(timestamp)
                pressures.append(pressure)

    return times, pressures


def show_logs(paths):
    figure, grid = plt.subplots(
        len(paths), 1, sharex=True, squeeze=False, figsize=(10, 3 + 2 * len(paths))
    )
    axes = grid[:, 0]
    figure.subplots_adjust(right=0.79, hspace=0.42, bottom=0.15)

    traces = []
    for axis in axes:
        trace, = axis.plot([], [], ".-")
        traces.append(trace)
        axis.set_yscale("log")
        axis.set_ylabel("Pressure (Pa)")
        axis.grid(True, which="major", alpha=0.35)

    time_axis = axes[-1]
    time_axis.set_xlabel("Log 1 time" if len(paths) == 2 else "Time")
    locator = mdates.AutoDateLocator()
    time_axis.xaxis.set_major_locator(locator)
    time_axis.xaxis.set_major_formatter(mdates.ConciseDateFormatter(locator))

    range_axis = figure.add_axes([0.81, 0.40, 0.17, 0.38])
    range_axis.set_title("Time range")
    selector = RadioButtons(range_axis, list(TIME_RANGES), active=len(TIME_RANGES) - 1)
    datasets = []

    def redraw(_label=None):
        first_times = datasets[0][0]
        start = first_times[0] if first_times else None
        extent = []

        for index, ((times, pressures, note), axis, trace, path) in enumerate(
            zip(datasets, axes, traces, paths)
        ):
            if index == 1 and times:
                if start is None:
                    times, pressures = [], []
                    note = "waiting for log 1"
                else:
                    offset = start - times[0]
                    times = [timestamp + offset for timestamp in times]

            axis.set_title(f"{path.name} ({note})" if note else path.name)
            trace.set_data(mdates.date2num(times), pressures)
            if times:
                extent.extend((min(times), max(times)))
                axis.relim()
                axis.autoscale_view(scalex=False)

        if first_times:
            duration = TIME_RANGES[selector.value_selected]
            if duration is None:
                left, right = min(extent), max(extent)
                if left == right:
                    left -= timedelta(seconds=1)
                    right += timedelta(seconds=1)
            else:
                right = max(first_times)
                left = right - duration
            time_axis.set_xlim(mdates.date2num(left), mdates.date2num(right))

        figure.canvas.draw_idle()

    def refresh():
        datasets.clear()
        for path in paths:
            try:
                times, pressures = read_log(path)
                note = "" if times else "waiting for data"
            except (OSError, UnicodeError):
                times, pressures, note = [], [], "unable to read log"
            datasets.append((times, pressures, note))
        redraw()

    refresh()
    selector.on_clicked(redraw)
    timer = figure.canvas.new_timer(interval=UPDATE_INTERVAL_MS)
    timer.add_callback(refresh)
    timer.start()
    try:
        plt.show()
    finally:
        timer.stop()
        plt.close(figure)


def main():
    parser = argparse.ArgumentParser(description="Plot one or two vacuum pressure logs.")
    parser.add_argument("logs", metavar="logfile", type=Path, nargs="+")
    args = parser.parse_args()
    if len(args.logs) > 2:
        parser.error("specify one or two log files")
    for path in args.logs:
        if not path.is_file():
            parser.error(f"log file not found: {path}")

    try:
        show_logs(args.logs)
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
