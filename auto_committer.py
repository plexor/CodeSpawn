#!/usr/bin/env python3
"""Simple git auto-committer for generating periodic repository activity."""

from __future__ import annotations

import argparse
import random
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path


def run(cmd: list[str], *, check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, check=check, text=True, capture_output=True)


def ensure_git_repo() -> None:
    result = run(["git", "rev-parse", "--is-inside-work-tree"], check=False)
    if result.returncode != 0 or result.stdout.strip() != "true":
        print("Error: current directory is not a git repository.", file=sys.stderr)
        sys.exit(1)


def append_activity(activity_file: Path) -> str:
    activity_file.parent.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).isoformat()
    line = f"{stamp}\n"
    with activity_file.open("a", encoding="utf-8") as f:
        f.write(line)
    return stamp


def commit_change(activity_file: Path, message: str, *, dry_run: bool = False, push: bool = False) -> None:
    stamp = datetime.now(timezone.utc).isoformat() if dry_run else append_activity(activity_file)
    final_message = message.format(timestamp=stamp)

    commands = [
        ["git", "add", str(activity_file)],
        ["git", "commit", "-m", final_message],
    ]
    if push:
        commands.append(["git", "push"])

    for cmd in commands:
        if dry_run:
            print("DRY RUN:", " ".join(cmd))
            continue

        result = run(cmd, check=False)
        if result.returncode != 0:
            print(f"Command failed: {' '.join(cmd)}", file=sys.stderr)
            if result.stdout:
                print(result.stdout, file=sys.stderr)
            if result.stderr:
                print(result.stderr, file=sys.stderr)
            sys.exit(result.returncode)
        if result.stdout.strip():
            print(result.stdout.strip())


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Create automated git commits by appending UTC timestamps to a file."
    )
    parser.add_argument(
        "--file",
        default="activity/activity.log",
        help="Path to file updated each run (default: activity/activity.log)",
    )
    parser.add_argument(
        "--message",
        default="chore: automated activity update {timestamp}",
        help="Commit message template. Supports {timestamp}.",
    )
    parser.add_argument(
        "--loop",
        action="store_true",
        help="Run continuously instead of committing once.",
    )
    parser.add_argument(
        "--min-seconds",
        type=int,
        default=1800,
        help="Minimum delay between commits in loop mode (default: 1800).",
    )
    parser.add_argument(
        "--max-seconds",
        type=int,
        default=7200,
        help="Maximum delay between commits in loop mode (default: 7200).",
    )
    parser.add_argument(
        "--push",
        action="store_true",
        help="Push to the current branch after each commit.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show git commands without executing them.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    ensure_git_repo()

    if args.min_seconds > args.max_seconds:
        print("Error: --min-seconds cannot be greater than --max-seconds.", file=sys.stderr)
        sys.exit(2)

    activity_file = Path(args.file)

    if not args.loop:
        commit_change(activity_file, args.message, dry_run=args.dry_run, push=args.push)
        return

    print(
        f"Auto-committer running. Delay range: {args.min_seconds}-{args.max_seconds} seconds."
    )
    while True:
        commit_change(activity_file, args.message, dry_run=args.dry_run, push=args.push)
        delay = random.randint(args.min_seconds, args.max_seconds)
        print(f"Sleeping for {delay} seconds...")
        time.sleep(delay)


if __name__ == "__main__":
    main()
