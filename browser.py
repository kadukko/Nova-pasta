import json
import subprocess
import sys
import shutil
from pathlib import Path

from profile_manager import get_profile

# Common Chrome paths on Windows
_CHROME_CANDIDATES = [
    Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
    Path(r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"),
    Path.home() / r"AppData\Local\Google\Chrome\Application\chrome.exe",
]


def find_chrome() -> str:
    # Check if chrome is on PATH
    found = shutil.which("chrome") or shutil.which("google-chrome")
    if found:
        return found

    for candidate in _CHROME_CANDIDATES:
        if candidate.exists():
            return str(candidate)

    raise FileNotFoundError(
        "Chrome nao encontrado. Instala o Google Chrome ou adiciona ao PATH."
    )


def _ensure_notification_permission(prefs_file: Path):
    """Write or update Chrome Preferences to auto-allow notifications for WhatsApp Web."""
    prefs = {}
    if prefs_file.exists():
        try:
            prefs = json.loads(prefs_file.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            prefs = {}

    # Navigate/create the nested structure for content settings
    profile = prefs.setdefault("profile", {})
    content_settings = profile.setdefault("content_settings", {})
    exceptions = content_settings.setdefault("exceptions", {})
    notifications = exceptions.setdefault("notifications", {})

    # 1 = ALLOW in Chrome's content setting model
    wa_key = "https://web.whatsapp.com:443,*"
    if wa_key not in notifications or notifications[wa_key].get("setting") != 1:
        notifications[wa_key] = {"setting": 1}
        prefs_file.write_text(json.dumps(prefs, indent=2, ensure_ascii=False), encoding="utf-8")


def launch_chrome(profile_id: str) -> subprocess.Popen:
    """Launch Chrome with a dedicated user-data-dir and debugging port."""
    profile = get_profile(profile_id)
    chrome = find_chrome()

    # Pre-grant notification permission for WhatsApp Web
    prefs_dir = Path(profile["dir"]) / "Default"
    prefs_dir.mkdir(parents=True, exist_ok=True)
    prefs_file = prefs_dir / "Preferences"
    _ensure_notification_permission(prefs_file)

    args = [
        chrome,
        f"--user-data-dir={profile['dir']}",
        f"--remote-debugging-port={profile['port']}",
        "--no-first-run",
        "--no-default-browser-check",
        "--disable-default-apps",
        "--enable-notifications",
        "https://web.whatsapp.com",
    ]

    proc = subprocess.Popen(
        args,
        creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if sys.platform == "win32" else 0,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    return proc


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: python browser.py <profile_id>")
        sys.exit(1)
    p = launch_chrome(sys.argv[1])
    print(f"Chrome lancado (PID {p.pid})")
