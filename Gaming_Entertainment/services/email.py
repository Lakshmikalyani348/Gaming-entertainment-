from datetime import datetime, timezone
from pathlib import Path


def send_notice(subject: str, body: str) -> None:
    """Development mailer: writes messages to instance/mail.log."""
    log_path = Path(__file__).resolve().parent.parent / "instance" / "mail.log"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    with log_path.open("a", encoding="utf-8") as handle:
        handle.write(f"[{stamp}] {subject}\n{body}\n{'-' * 40}\n")
