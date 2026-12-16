# Flask + Redis Visit Counter

A small multi-container application: a Python **Flask** web app that uses a **Redis** database to count visits. The Flask app is containerised with its own Dockerfile, Redis runs from the official image, and both are run together with **Docker Compose**.

Built as part of my DevOps learning journey, to practise containerising an application and connecting two services.

---

## What it does

| Route | Description |
|---|---|
| `/` | Displays a welcome message |
| `/count` | Increments a visit counter stored in Redis and displays the new total |

The counter uses Redis's `INCR` command, which is **atomic**: Redis handles one command at a time, so two visitors arriving at the same moment can never overwrite each other's count (no race condition).

---

## Architecture

```
            Your browser
                 │
                 │  http://localhost:5000
                 ▼
 ┌────────────── Compose network ──────────────┐
 │                                             │
 │   ┌───────────┐   "redis":6379  ┌────────┐  │
 │   │    web    │ ──────────────▶ │ redis  │  │
 │   │  (Flask)  │                 │        │  │
 │   └───────────┘                 └───┬────┘  │
 │                                     │       │
 └─────────────────────────────────────┼───────┘
                                       ▼
                         Named volume: redis-data (/data)
```

- **web** is built from the `Dockerfile` in this folder and publishes port `5000` so the browser can reach it.
- **redis** runs from the official `redis` image.
- `web` reaches Redis over the private Compose network using the **service name** `redis`. Docker's built-in DNS turns the name into the Redis container's address.
- Redis data is stored on the named volume `redis-data`, mounted at `/data`, so the count survives `docker compose down` / `up`.

---

## Project structure

```
.
├── app.py               # Flask app with / and /count routes
├── requirements.txt     # Python dependencies (flask, redis)
├── Dockerfile           # Builds the Flask image
├── docker-compose.yml   # Defines and connects both services
├── .dockerignore        # Keeps Compose files, cache files, secrets etc. out of the image
└── .gitignore
```

The whole folder is the build context for the Flask image, so `.dockerignore` makes sure only the files the app needs (`app.py` and `requirements.txt`) end up inside it.

---

## Prerequisites

- Docker Engine
- Docker Compose (v2, the `docker compose` plugin)

Check with:

```bash
docker --version
docker compose version
```

---

## Getting started

Clone the repo and, from this folder, start both services:

```bash
docker compose up --build
```

Then open:

- http://localhost:5000/
- http://localhost:5000/count (refresh to watch the counter go up)

To run in the background, add `-d`:

```bash
docker compose up --build -d
```

---

## Configuration

The Flask app reads its Redis connection details from environment variables, set in `docker-compose.yml`:

| Variable | Default | Description |
|---|---|---|
| `REDIS_HOST` | `redis` | Hostname of the Redis service |
| `REDIS_PORT` | `6379` | Port Redis listens on |

Because the settings come from the environment, the same image can run anywhere just by changing these values, with no code changes or rebuild.

### Ports

| Service | Published port | Purpose |
|---|---|---|
| web | `5000:5000` | Access the app from the browser |
| redis | `6379:6379` | Access Redis directly from the host for local testing |

---

## Data persistence

Redis keeps data in memory and saves snapshots to `/data`. The `redis-data` volume is mounted there, so:

| Command | What happens to the count |
|---|---|
| `docker compose down` then `up` | ✅ Kept (the volume survives) |
| `docker compose down -v` | ❌ Reset (`-v` deletes the volume) |

⚠️ Use `down -v` with care. On a real system it deletes the database.

---

## Useful commands

```bash
docker compose ps                         # List running services
docker compose logs web                   # View Flask logs
docker compose exec redis redis-cli       # Open the Redis CLI
docker compose exec web env               # See environment variables inside web
docker volume ls                          # List volumes
docker compose down                       # Stop and remove containers (keeps data)
```

Inside `redis-cli`, `GET visits` shows the current count.

---

## Troubleshooting

Problems I hit while building this, and what they mean:

| Error | Cause | Fix |
|---|---|---|
| `Connection refused` connecting to `localhost:6379` | Inside a container, `localhost` is the container itself, not Redis | Use the service name (`redis`) as the host |
| `Name or service not known` | The host in the app doesn't match a service name in `docker-compose.yml` | Make both names match exactly |
| `python: can't open file 'app.py'` | `app.py` was never copied into the image | Add a `COPY` step and rebuild |
| `the Dockerfile cannot be empty` | Built from the wrong folder, or the Dockerfile wasn't saved | Check `pwd` and `cat Dockerfile` |
| Code changes not showing | The container runs the old image | Rebuild with `docker compose up --build` |

---

## What I learned

- How to write a Dockerfile, and why layer order matters (copy `requirements.txt` and install **before** copying code, for faster rebuilds)
- The difference between an **image** and a **container**
- What a **build context** is, and how `.dockerignore` controls what gets copied into an image
- How Compose creates a private network where services find each other **by name**
- The difference between `EXPOSE` (documentation) and `ports:` (actually publishing a port)
- Why `0.0.0.0` is needed for an app inside a container
- How **named volumes** keep data alive when containers are removed
- Configuring containers with **environment variables** instead of hard-coded values
- Using `INCR` to avoid a race condition
