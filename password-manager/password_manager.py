"""A local encrypted password vault.

The master password is never stored. A key is derived with PBKDF2-HMAC-SHA256
and Fernet provides authenticated encryption for the complete vault payload.
"""
from __future__ import annotations

import base64
import getpass
import json
import os
import secrets
import string
import tempfile
from pathlib import Path
from typing import Callable

from cryptography.fernet import Fernet, InvalidToken
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

VAULT_PATH = Path.home() / ".tenny_password_vault.json"
ITERATIONS = 600_000
VERIFIER = b"tenny-password-vault-verification-v1"


def derive_fernet(master_password: str, salt: bytes, iterations: int = ITERATIONS) -> Fernet:
    if len(master_password) < 12:
        raise ValueError("Use a master password with at least 12 characters.")
    kdf = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=iterations)
    key = base64.urlsafe_b64encode(kdf.derive(master_password.encode("utf-8")))
    return Fernet(key)


def atomic_write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary_name = tempfile.mkstemp(prefix=f".{path.name}.", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(content)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary_name, path)
        try:
            os.chmod(path, 0o600)
        except OSError:
            pass  # Windows may not support POSIX permission bits.
    finally:
        if os.path.exists(temporary_name):
            os.unlink(temporary_name)


class PasswordVault:
    def __init__(self, path: Path = VAULT_PATH):
        self.path = path
        self.fernet: Fernet | None = None
        self.entries: dict[str, dict[str, str]] = {}

    def create(self, master_password: str) -> None:
        if self.path.exists():
            raise FileExistsError("A vault already exists. Unlock it instead.")
        salt = secrets.token_bytes(16)
        self.fernet = derive_fernet(master_password, salt)
        self.entries = {}
        self._save(salt)

    def unlock(self, master_password: str) -> None:
        try:
            document = json.loads(self.path.read_text(encoding="utf-8"))
            if document.get("version") != 1:
                raise ValueError("Unsupported vault format.")
            salt = base64.b64decode(document["salt"], validate=True)
            cipher = derive_fernet(master_password, salt)
            cipher.decrypt(document["verifier"].encode("ascii"))
            plaintext = cipher.decrypt(document["vault"].encode("ascii"))
            entries = json.loads(plaintext.decode("utf-8"))
            if not isinstance(entries, dict):
                raise ValueError("Vault contents are invalid.")
        except InvalidToken as exc:
            raise ValueError("Incorrect master password or damaged vault.") from exc
        self.fernet = cipher
        self.entries = entries

    def _save(self, salt: bytes | None = None) -> None:
        if self.fernet is None:
            raise RuntimeError("Unlock the vault first.")
        if salt is None:
            current = json.loads(self.path.read_text(encoding="utf-8"))
            salt = base64.b64decode(current["salt"])
        document = {
            "version": 1,
            "salt": base64.b64encode(salt).decode("ascii"),
            "verifier": self.fernet.encrypt(VERIFIER).decode("ascii"),
            "vault": self.fernet.encrypt(json.dumps(self.entries, sort_keys=True).encode("utf-8")).decode("ascii"),
        }
        atomic_write(self.path, json.dumps(document, indent=2))

    def add(self, service: str, username: str, password: str) -> None:
        self._require_unlocked()
        service = service.strip()
        if not service or not username:
            raise ValueError("Service and username are required.")
        self.entries[service] = {"username": username, "password": password}
        self._save()

    def get(self, service: str) -> dict[str, str]:
        self._require_unlocked()
        try:
            return self.entries[service]
        except KeyError as exc:
            raise KeyError(f"No entry named '{service}'.") from exc

    def delete(self, service: str) -> None:
        self._require_unlocked()
        if service not in self.entries:
            raise KeyError(f"No entry named '{service}'.")
        del self.entries[service]
        self._save()

    def list_services(self) -> list[str]:
        self._require_unlocked()
        return sorted(self.entries)

    def _require_unlocked(self) -> None:
        if self.fernet is None:
            raise RuntimeError("Unlock the vault first.")


def generate_password(length: int = 20) -> str:
    if length < 12 or length > 128:
        raise ValueError("Password length must be between 12 and 128.")
    alphabet = string.ascii_letters + string.digits + "!@#$%^&*()-_=+"
    while True:
        candidate = "".join(secrets.choice(alphabet) for _ in range(length))
        if (any(c.islower() for c in candidate) and any(c.isupper() for c in candidate)
                and any(c.isdigit() for c in candidate)
                and any(c in "!@#$%^&*()-_=+" for c in candidate)):
            return candidate


def run_cli(path: Path = VAULT_PATH, prompt: Callable[[str], str] = input,
            secret_prompt: Callable[[str], str] = getpass.getpass) -> None:
    vault = PasswordVault(path)
    if path.exists():
        master = secret_prompt("Master password: ")
        vault.unlock(master)
        print("Vault unlocked.")
    else:
        print("Create a master password (minimum 12 characters).")
        master = secret_prompt("New master password: ")
        confirmation = secret_prompt("Confirm master password: ")
        if master != confirmation:
            print("Passwords did not match.")
            return
        vault.create(master)
        print("Encrypted vault created.")

    while True:
        print("\n1. Add/update entry  2. List services  3. Retrieve entry")
        print("4. Delete entry      5. Generate password  6. Lock/exit")
        choice = prompt("Choose an option: ").strip()
        try:
            if choice == "1":
                service = prompt("Service: ")
                username = prompt("Username/email: ")
                password = secret_prompt("Password to store: ")
                vault.add(service, username, password)
                print("Entry encrypted and saved.")
            elif choice == "2":
                services = vault.list_services()
                print("\n".join(services) if services else "Vault is empty.")
            elif choice == "3":
                service = prompt("Service: ")
                entry = vault.get(service)
                print(f"Username: {entry['username']}\nPassword: {entry['password']}")
            elif choice == "4":
                vault.delete(prompt("Service to delete: "))
                print("Entry deleted.")
            elif choice == "5":
                length = int(prompt("Length (12-128): "))
                print(generate_password(length))
            elif choice == "6":
                print("Vault locked. Goodbye.")
                return
            else:
                print("Choose a number from 1 to 6.")
        except (ValueError, KeyError, RuntimeError) as exc:
            print(f"Error: {exc}")


if __name__ == "__main__":
    try:
        run_cli()
    except (ValueError, FileExistsError, OSError) as error:
        print(f"Could not open vault: {error}")
