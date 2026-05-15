import argparse
import json
import random
import time
from pathlib import Path
from typing import Any, Dict, List

try:
    from rich.console import Console
    from rich.table import Table
except ImportError:
    print("Missing dependency: rich")
    print("Install it with: pip install rich")
    raise SystemExit(1)


Robot = Dict[str, Any]
console = Console()
VALID_STATUSES = {"active", "idle", "error"}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Robot Status Monitor CLI Dashboard")
    parser.add_argument(
        "--file",
        default="robots.json",
        help="Path to robots JSON file (default: robots.json)",
    )
    parser.add_argument(
        "--watch",
        action="store_true",
        help="Refresh the dashboard every 3 seconds",
    )
    parser.add_argument(
        "--simulate",
        action="store_true",
        help="Simulate telemetry changes on each refresh (works with --watch)",
    )
    return parser.parse_args()


def load_robots(file_path: Path) -> List[Robot]:
    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    with file_path.open("r", encoding="utf-8") as f:
        data = json.load(f)

    if not isinstance(data, list):
        raise ValueError("JSON root must be an array of robots")

    validated: List[Robot] = []
    for index, robot in enumerate(data, start=1):
        validate_robot(robot, index)
        validated.append(robot)
    return validated


def validate_robot(robot: Robot, index: int) -> None:
    required_fields = ["id", "battery", "temperature", "status", "last_seen"]
    for field in required_fields:
        if field not in robot:
            raise ValueError(f"Robot #{index} is missing required field: {field}")

    if not isinstance(robot["id"], str):
        raise ValueError(f"Robot #{index}: id must be a string")

    battery = robot["battery"]
    if not isinstance(battery, (int, float)) or not (0 <= battery <= 100):
        raise ValueError(f"Robot #{index}: battery must be a number between 0 and 100")

    temperature = robot["temperature"]
    if not isinstance(temperature, (int, float)):
        raise ValueError(f"Robot #{index}: temperature must be a number")

    status = str(robot["status"]).lower()
    if status not in VALID_STATUSES:
        raise ValueError(
            f"Robot #{index}: status must be one of {sorted(VALID_STATUSES)}"
        )
    robot["status"] = status

    if not isinstance(robot["last_seen"], str):
        raise ValueError(f"Robot #{index}: last_seen must be an ISO timestamp string")


def battery_bar(battery_percent: float, width: int = 10) -> str:
    filled = round((battery_percent / 100) * width)
    empty = width - filled
    bar = "█" * filled + "░" * empty
    return f"{bar} {battery_percent:.0f}%"


def temperature_style(temperature_c: float) -> str:
    if temperature_c < 60:
        return "green"
    if temperature_c < 80:
        return "yellow"
    return "red"


def status_label(status: str) -> str:
    mapping = {
        "active": "[bold green]ACTIVE[/bold green]",
        "idle": "[bold yellow]IDLE[/bold yellow]",
        "error": "[bold red]ERROR[/bold red]",
    }
    return mapping.get(status, status.upper())


def summarize(robots: List[Robot]) -> Dict[str, float]:
    total = len(robots)
    error_count = sum(1 for r in robots if r["status"] == "error")
    avg_battery = sum(float(r["battery"]) for r in robots) / total if total else 0.0
    return {
        "total": total,
        "errors": error_count,
        "avg_battery": avg_battery,
    }


def render_dashboard(robots: List[Robot]) -> None:
    console.rule("[bold cyan]ROBOT DASHBOARD")
    
    table = Table(show_header=True, header_style="bold white")
    table.add_column("ID", style="bold", justify="left")
    table.add_column("Battery", justify="left")
    table.add_column("Temp", justify="right")
    table.add_column("Status", justify="center")
    table.add_column("Last Seen", justify="left")

    for robot in robots:
        temp = float(robot["temperature"])
        temp_color = temperature_style(temp)
        table.add_row(
            str(robot["id"]),
            battery_bar(float(robot["battery"])),
            f"[{temp_color}]{temp:.0f}°C[/{temp_color}]",
            status_label(robot["status"]),
            str(robot["last_seen"]),
        )

    summary = summarize(robots)

    console.print(table)
    console.print(
        f"\n[bold]Total:[/bold] {summary['total']}"
        f"  |  [bold red]Errors:[/bold red] {summary['errors']}"
        f"  |  [bold]Avg Battery:[/bold] {summary['avg_battery']:.0f}%"
    )


def simulate_updates(robots: List[Robot]) -> None:
    # Slight random movement to mimic live telemetry updates.
    for robot in robots:
        robot["battery"] = max(0, min(100, float(robot["battery"]) + random.uniform(-3, 1)))
        robot["temperature"] = max(20, min(100, float(robot["temperature"]) + random.uniform(-2, 2)))

        if robot["temperature"] >= 85:
            robot["status"] = "error"
        elif robot["temperature"] >= 60 and robot["status"] == "active":
            robot["status"] = random.choice(["active", "idle"])
        elif robot["status"] == "error" and robot["temperature"] < 75:
            robot["status"] = random.choice(["idle", "active"])


def run_watch_loop(robots: List[Robot], simulate: bool) -> None:
    while True:
        console.clear()
        render_dashboard(robots)
        if simulate:
            simulate_updates(robots)
        time.sleep(3)


def main() -> None:
    args = parse_args()
    file_path = Path(args.file)

    try:
        robots = load_robots(file_path)
    except (FileNotFoundError, json.JSONDecodeError, ValueError) as exc:
        console.print(f"[bold red]Error:[/bold red] {exc}")
        raise SystemExit(1)

    if args.watch:
        try:
            run_watch_loop(robots, args.simulate)
        except KeyboardInterrupt:
            console.print("\n[dim]Stopped dashboard watch mode.[/dim]")
            return

    render_dashboard(robots)


if __name__ == "__main__":
    main()
