# Auto Committer Usage

Run a single automated commit:

```bash
python3 auto_committer.py
```

Run continuously with randomized delays:

```bash
python3 auto_committer.py --loop --min-seconds 3600 --max-seconds 14400 --push
```

Use a custom commit message format:

```bash
python3 auto_committer.py --message "chore: keep graph active {timestamp}"
```

Dry run without making commits:

```bash
python3 auto_committer.py --dry-run
```
