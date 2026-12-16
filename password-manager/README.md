# Secure Local Password Manager

A Python command-line password vault that encrypts stored credentials locally. It uses PBKDF2-HMAC-SHA256 to derive an encryption key from a master password and Fernet authenticated encryption to protect the vault contents.

## Features

- Master password is not stored in the vault.
- Key derivation uses a random 16-byte salt and PBKDF2-HMAC-SHA256 (600,000 iterations).
- Fernet authenticated encryption protects the complete vault payload.
- Add/update, list, retrieve and delete credential entries.
- Generate strong random passwords using Python's `secrets` module.
- Writes changes atomically and attempts to restrict vault file permissions to the current user.
- Unit tests check that plaintext credentials are not written to disk and incorrect master passwords are rejected.

## Requirements

- Python 3.10+
- `cryptography` package

## Setup

```bash
cd password-manager
python -m venv .venv
# macOS/Linux
source .venv/bin/activate
# Windows: .venv\Scripts\activate
pip install -r requirements.txt
python password_manager.py
```

On first launch, create a master password of at least 12 characters. Later launches ask for the same master password to unlock the vault. The encrypted vault is stored at `~/.tenny_password_vault.json`.

## Important security notes

- If you forget the master password, the vault cannot be recovered. Keep a secure backup of the encrypted vault file.
- Anyone who can access an unlocked computer account may be able to use the vault. Lock your device and keep your operating system updated.
- This is an educational local application, not an independently audited enterprise password manager. Do not use it as your only protection for critical accounts until it has undergone a security review.
- Do not commit your real vault file, master password or actual credentials to GitHub.

## Run tests

```bash
python -m unittest discover -s tests -v
```

## Technology

Python, PBKDF2-HMAC-SHA256, Fernet authenticated encryption, JSON, pathlib, getpass, secrets and unittest.
