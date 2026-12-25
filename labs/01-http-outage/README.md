# Lab 01 · Diagnose a local HTTP outage

[All labs](../../README.md)

Docker Compose · Nginx · Linux · Incident response

A web endpoint stops responding. Is the application returning an error, or is there no server listening? This hands-on exercise uses a controlled outage to show how to tell the difference.

[Run the lab](#1-establish-a-baseline) · [Diagnose the outage](#3-investigate) · [Verify recovery](#4-restore-and-verify)

## 1. Establish a baseline

Start at the repository root with Docker Compose v2, curl and port 18080 free. Stay in the same terminal and directory until cleanup. The [Compose file](compose.yaml) binds Nginx only to localhost.

```bash
cd labs/01-http-outage
docker compose config --quiet
docker compose up -d
url=http://127.0.0.1:18080/
curl --retry 5 --retry-connrefused -sS -o /dev/null -w 'HTTP %{http_code}\n' "$url"
```

**Expected result** — HTTP 200. If startup fails, check Docker, the image pull and the host port before proceeding.

## 2. Trigger a controlled outage

Stop only the lab web service and repeat the request.

```bash
docker compose stop web
curl -sS --max-time 3 -o /dev/null -w 'HTTP %{http_code}\n' "$url"
echo "curl exit code = $?"
```

Expect a nonzero exit code. A connection refusal typically produces exit code 7. The displayed 000 means curl received no HTTP response. An HTTP 500 would mean a server actually answered.

## 3. Investigate

```bash
docker compose ps -a
docker compose logs --tail 20 web
```

| Signal | Interpretation |
| --- | --- |
| The container is listed as exited | The web process has stopped. A clean shutdown can still cause downtime. |
| An earlier GET succeeded | The endpoint worked before the interruption. |
| No new access log for the failed request | Consistent with failure before Nginx could handle the request. Check container state alongside logs. |

**Decision** — Start the existing container. The deliberate stop explains the outage, so rebuilding the image would add an unnecessary variable.

## 4. Restore and verify

```bash
docker compose start web
docker compose ps
curl --retry 5 --retry-connrefused -sS -o /dev/null -w 'HTTP %{http_code}\n' "$url"
docker compose logs --tail 5 web
```

Recovery requires both a running container and a fresh HTTP 200. Match the request to a new access log entry.

### Clean up

```bash
docker compose down
```

This removes the lab container and network. The Compose file stays in the repository. Return to the repository root with `cd ../..`.
