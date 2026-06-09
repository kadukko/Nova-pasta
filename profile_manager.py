import hashlib
import json
import os
import secrets
import sys
import shutil
from pathlib import Path


def _data_dir() -> Path:
    """Store profiles inside LOCALAPPDATA — hidden from casual browsing."""
    base = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
    return base / "cmp" / "data"


DATA_DIR = _data_dir()
META_FILE = DATA_DIR / ".meta"
BASE_PORT = 9200


def _ensure_dirs():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not META_FILE.exists():
        META_FILE.write_text("[]", encoding="utf-8")


def _load_meta() -> list[dict]:
    _ensure_dirs()
    return json.loads(META_FILE.read_text(encoding="utf-8"))


def _save_meta(data: list[dict]):
    _ensure_dirs()
    META_FILE.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def _next_port(profiles: list[dict]) -> int:
    used = {p["port"] for p in profiles}
    port = BASE_PORT
    while port in used:
        port += 1
    return port


def _random_id() -> str:
    """Generate a random 12-char hex ID — no relation to the profile name."""
    return secrets.token_hex(6)


def list_profiles() -> list[dict]:
    return _load_meta()


def create_profile(name: str) -> dict:
    profiles = _load_meta()
    if any(p["name"] == name for p in profiles):
        raise ValueError(f"Perfil '{name}' ja existe.")

    profile_id = _random_id()
    existing_ids = {p["id"] for p in profiles}
    while profile_id in existing_ids:
        profile_id = _random_id()

    profile_dir = DATA_DIR / profile_id
    profile_dir.mkdir(exist_ok=True)

    port = _next_port(profiles)
    profile = {
        "id": profile_id,
        "name": name,
        "dir": str(profile_dir),
        "port": port,
    }
    profiles.append(profile)
    _save_meta(profiles)
    return profile


def rename_profile(profile_id: str, new_name: str):
    profiles = _load_meta()
    if any(p["name"] == new_name and p["id"] != profile_id for p in profiles):
        raise ValueError(f"Perfil '{new_name}' ja existe.")

    for p in profiles:
        if p["id"] == profile_id:
            p["name"] = new_name
            _save_meta(profiles)
            return
    raise ValueError(f"Perfil '{profile_id}' nao encontrado.")


def delete_profile(profile_id: str):
    profiles = _load_meta()
    profile = next((p for p in profiles if p["id"] == profile_id), None)
    if not profile:
        raise ValueError(f"Perfil '{profile_id}' nao encontrado.")

    profile_dir = Path(profile["dir"])
    if profile_dir.exists():
        shutil.rmtree(profile_dir, ignore_errors=True)

    profiles = [p for p in profiles if p["id"] != profile_id]
    _save_meta(profiles)


def get_profile(profile_id: str) -> dict:
    profiles = _load_meta()
    profile = next((p for p in profiles if p["id"] == profile_id), None)
    if not profile:
        raise ValueError(f"Perfil '{profile_id}' nao encontrado.")
    return profile


# ------------------------------------------------------------------ Password

def _hash_password(password: str, salt: bytes | None = None) -> tuple[str, str]:
    """Hash a password with a random salt. Returns (hash_hex, salt_hex)."""
    if salt is None:
        salt = os.urandom(16)
    h = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations=100_000)
    return h.hex(), salt.hex()


def set_password(profile_id: str, password: str):
    """Set or update the password for a profile. Empty string removes it."""
    profiles = _load_meta()
    for p in profiles:
        if p["id"] == profile_id:
            if password:
                hash_hex, salt_hex = _hash_password(password)
                p["password_hash"] = hash_hex
                p["password_salt"] = salt_hex
            else:
                p.pop("password_hash", None)
                p.pop("password_salt", None)
            _save_meta(profiles)
            return
    raise ValueError(f"Perfil '{profile_id}' nao encontrado.")


def check_password(profile_id: str, password: str) -> bool:
    """Verify a password against the stored hash. Returns True if correct."""
    profile = get_profile(profile_id)
    stored_hash = profile.get("password_hash")
    stored_salt = profile.get("password_salt")
    if not stored_hash or not stored_salt:
        return True
    salt = bytes.fromhex(stored_salt)
    h, _ = _hash_password(password, salt)
    return h == stored_hash


def has_password(profile_id: str) -> bool:
    """Check if a profile has a password set."""
    profile = get_profile(profile_id)
    return bool(profile.get("password_hash"))
