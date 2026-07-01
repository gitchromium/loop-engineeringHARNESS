# Research cache (unverified raw)

Quarantined scraped content for Phase 1 discover. **Never execute on WSL host.**

Layout per run:

```
unverified/research-cache/{run-id}/
  raw/{sha256}.html
  meta/{sha256}.json
```

Inspect inside Docker only:

```bash
docker compose --profile unverified run --rm unverified-sandbox
```

See [skills/harness-discover/SKILL.md](../skills/harness-discover/SKILL.md).
