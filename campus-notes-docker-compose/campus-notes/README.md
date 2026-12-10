# Campus Notes — DevOps Activity 2
Classroom demonstration of Docker Compose orchestration (Flask + PostgreSQL).

## Windows PowerShell
Open Docker Desktop and wait for the engine to be running. Open this folder in VS Code.

```powershell
Copy-Item .env.example .env
docker compose config --quiet
docker compose up -d --build
docker compose ps
docker compose logs web
```
Open http://localhost:8082. Save a note, then verify:

```powershell
Invoke-RestMethod http://localhost:8082/health
docker compose exec db psql -U campus_user -d campus_notes -c "SELECT id, title, content FROM notes ORDER BY id;"
docker network inspect campus-notes_default
docker volume inspect campus-notes_postgres_data
```

## Persistence test
Save a note first. Run `docker compose down`, then `docker compose up -d`. Refresh the browser after `docker compose ps` shows the services running. The note remains. Do not use `docker compose down -v` unless you want to delete the database permanently.

## Modify code
Run `docker compose up -d --build` after editing the app. The database volume is preserved.

## Troubleshooting
- Docker daemon: start Docker Desktop, verify `docker info`.
- Port 8082 in use: change the host-side port in compose.yaml (e.g. 8083) and open the new URL.
- Database errors: inspect `docker compose logs db` and `docker compose logs web`.
- If you change the password after the volume was initialized, PostgreSQL does not automatically update the existing password. Restore the original password or change it inside PostgreSQL. Delete the volume only if all stored notes are disposable.

## Scope
Local-only demo: published web port is bound to localhost, database port is not published, Flask development server is not for production, no user accounts or CSRF protection. Use the example password only for this disposable classroom setup. Do not commit .env.
