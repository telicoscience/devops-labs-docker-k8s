# DevOps Labs · Docker to Kubernetes

**Lab 01 · Diagnose a local HTTP outage**  
Docker Compose · Nginx · Linux · Incident response

A web endpoint stops responding. Is the application returning an error, or is there no server listening? This hands-on exercise uses a controlled outage to show how to tell the difference.

[Run the lab](#1-establish-a-baseline) · [Diagnose the outage](#3-investigate) · [Verify recovery](#4-restore-and-verify) · [Roadmap](#roadmap)

```mermaid
flowchart LR
    A[curl] -->|127.0.0.1 port 18080| B[Docker port mapping]
    B -->|port 80| C[Nginx]
    D[Docker Compose] -. stop / start .-> C
```

## 1. Establish a baseline

Use a local Linux or macOS terminal with Docker running, Compose v2 and curl. Keep the same shell throughout. The commands create a temporary directory and bind the web server to the loopback interface. Use a machine where port 18080 is free.

```bash
lab_dir=$(mktemp -d) && cd "$lab_dir"
cat > compose.yaml <<'YAML'
services:
  web:
    image: nginx:alpine
    ports:
      - "127.0.0.1:18080:80"
YAML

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

This removes the lab container and project network. The temporary Compose file and cached image remain available locally.

## Course projects · Flask and MongoDB

Explore two versions of a training project, preserved with the [original MIT license](curso-devops/projeto_full/LICENSE).

| Directory | What to inspect |
| --- | --- |
| [rest-api-flask](curso-devops/rest-api-flask/) | [Compose stack](curso-devops/rest-api-flask/docker-compose.yml), [API tests](curso-devops/rest-api-flask/tests/test_application.py) and a [CI/CD example](curso-devops/rest-api-flask/.github/workflows/main.yml) |
| [projeto_full](curso-devops/projeto_full/) | Course reference implementation with a [Dockerfile](curso-devops/projeto_full/Dockerfile) and [Makefile](curso-devops/projeto_full/Makefile) |

These are local exercises with example database credentials. Run only one stack at a time on an isolated development machine. Both use port 5000 and the same MongoDB container name. The nested workflow is for reference and does not deploy from this repository.

## Roadmap

| Status | Exercise | Question |
| --- | --- | --- |
| Available in this README | Docker Compose outage | Can a clean exit cause an outage? |
| Planned | Health checks and monitoring | How can we detect an unresponsive process that is still running? |
| Planned | Kubernetes probes | When should a pod stop receiving traffic, and when should it restart? |

## Related work

In [EduTrack](https://github.com/telicoscience/EduTrack-Microservices), I use [Docker Compose](https://github.com/telicoscience/EduTrack-Microservices/blob/main/docker-compose.yml) to run six PostgreSQL databases and RabbitMQ locally. The [notification service design](https://github.com/telicoscience/EduTrack-Microservices/blob/main/docs/messaging-and-notifications.md) explores a different failure mode — what happens when a consumer cannot process a message.

[Télico Oliveira](https://github.com/telicoscience) · [Portfolio](https://telicooliveira.com.br)
