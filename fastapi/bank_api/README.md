# GEMINI.md - Bank API Project Context

## Tech Stack
- FastAPI
- SQLModel (SQLite)
- Uvicorn server
- GEMINI-CLI for testing

## Endpoints
- POST /auth → authenticate user (name, pin_number)
- POST /bank-transfer.. → transfer money (recipients_name, amount)

## Rules
- Users are created on first /auth if not exist (default balance = 1000)
- PIN is plain text for demo only
- After transfer, re-authenticate receiver to see updated balance
- Use `gemini http post` to test

## Example Flow
1. `gemini http post /auth name=Alice pin_number=1234`
2. `gemini http post /bank-transfer name=Alice pin_number=1234 recipients_name=Bob amount=300`
3. `gemini http post /auth name=Bob pin_number=0000` → see balance = 1300