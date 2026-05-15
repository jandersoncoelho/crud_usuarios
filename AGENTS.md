# AGENTS.md — CRUD Usuários

## Stack

- Python 3, CustomTkinter (desktop GUI), SQLCipher (AES-256 encrypted SQLite)
- MVC: `controllers/` (validation + orchestration), `models/` (database + entities), `ui/` (frames, dialogs, styles)
- Entrypoint: `main.py` -> `app.py` -> `App(ctk.CTk)`

## Commands

| Action | Command |
|--------|---------|
| Run app | `python main.py` |
| Tests | `python -m pytest -q tests/` |
| Install deps | `pip install -r requirements.txt` |
| Build .exe | `.\build.ps1` (Windows only, --onedir, NOT --onefile) |

## Architecture

- `controllers/user_controller.py` validates input then delegates to `models/database.py`
- `models/database.py` owns SQLCipher connection; `PRAGMA key` must be 1st statement after connect
- `ui/frames.py` (SidebarFrame, ContentFrame), `ui/dialog.py` (UserDialog modal), `ui/styles.py` (color constants)
- No framework-specific config (no pyproject.toml, no formatter config)
- Database `usuarios.db` auto-created on first run

## Key facts

- All names, comments, and strings are in **Brazilian Portuguese**
- DB encryption key: env var `DB_KEY` (obrigatório — `RuntimeError` se ausente, validado em `models/database.py:23-28`)
- Tests mock `models.database` with monkeypatch — no real DB needed
- Existing style guide at `.github/copilot-instructions.md` (keep comments, SRP, explicit types, early returns)
- `.gitignore` covers `*.db`, `.venv/`, `dist/`, `build/`, `__pycache__/`
