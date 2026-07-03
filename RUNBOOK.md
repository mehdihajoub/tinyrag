# Runbook

## Deploy
Merge to `main`; approve the production gate in the Actions tab.

## Roll back
Re-run the Deploy workflow pinned to the previous commit SHA tag
(the old image is already in GHCR — no rebuild needed).

## Restore the database
docker compose exec -T db psql -U tinyrag tinyrag < backup.sql
