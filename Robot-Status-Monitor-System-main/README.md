
A lightweight command-line dashboard for monitoring robot telemetry from a JSON file.

It displays:

- Robot ID
- Battery level (with visual bar)
- Temperature (color-coded)
- Status (`active`, `idle`, `error`)
- Last-seen timestamp
- Summary metrics (total robots, error count, average battery)

## Features

- Reads and validates robot data from JSON
- Friendly terminal UI powered by Rich tables
- Optional watch mode with periodic refresh
- Optional telemetry simulation for live-demo behavior
- Clear validation and error messages

## Project Structure

- `robot_dashboard.py`: Main CLI application
- `robots.json`: Sample robot dataset

## Requirements

- Python 3.8+
- `rich`

Install dependency:

```bash
pip install rich
```

## Usage

Run with default file (`robots.json`):

```bash
python robot_dashboard.py
```

Use a custom input file:

```bash
python robot_dashboard.py --file path/to/robots.json
```

Run in watch mode (refresh every 3 seconds):

```bash
python robot_dashboard.py --watch
```

Run in watch mode and simulate changing telemetry values:

```bash
python robot_dashboard.py --watch --simulate
```

Stop watch mode with `Ctrl+C`.

## Input Data Format

The input JSON must be an array of robot objects.

Required fields per robot:

- `id` (string)
- `battery` (number, 0 to 100)
- `temperature` (number)
- `status` (`active`, `idle`, or `error`)
- `last_seen` (ISO timestamp string)

Example:

```json
[
  {
    "id": "R1",
    "battery": 62,
    "temperature": 45,
    "status": "active",
    "last_seen": "2026-04-18T10:15:00Z"
  }
]
```

## Error Handling

The app exits with an error if:

- The file does not exist
- JSON is invalid
- JSON root is not an array
- A robot record is missing required fields
- Field types or status values are invalid

## Notes

- In simulation mode, battery and temperature are adjusted randomly each refresh.
- Robot status may change automatically based on simulated temperature thresholds.
