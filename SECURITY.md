⚠️ Security guide for this repository

- Never commit secrets (API keys, DB passwords, private keys).
- Use a local `.env` file (ignored by `.gitignore`) to store sensitive env vars.
- Use `.env.example` to show which env vars are required (no real secrets).
- If you accidentally commit secrets, rotate them immediately and remove them from Git history (use `git filter-repo` or `bfg` and rotate the credentials).

Commands to create a local .env (example):

```bash
cp .env.example .env
# then edit .env to fill real values
```

If you need help removing secrets from history, tell me and I can guide or run commands for you.