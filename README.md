# DevOps Labs · Docker to Kubernetes

Two local exercises explore the same question at different layers of a web service. **What can we learn from a successful HTTP response, and what still needs to be checked?**

[HTTP outage](labs/01-http-outage/) · [Flask API](curso-devops/rest-api-flask/) · [Engineering roadmap](https://github.com/telicoscience/devops-labs-docker-k8s/issues/1)

| Start here | What you do | Evidence to collect |
| --- | --- | --- |
| [01 · Nginx outage](labs/01-http-outage/) | Stop a container, inspect its status and logs, then restore it. | Compare the curl exit code with the HTTP status before and after recovery. |
| [02 · Flask and MongoDB](curso-devops/rest-api-flask/) | Test the API in isolation, then run two containers and query the database through Flask. | Compare the response from `/` with the one from `/users`. Only the second reads MongoDB. |

The labs are independent. The first uses port **18080** and the second uses **5000**. Both are local training environments. Use synthetic records only.

## Run the API tests

From the repository root on Linux or macOS, use Python 3.12 and Make. The suite uses an in-memory MongoDB substitute, so Docker is optional for this step.

```bash
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r curso-devops/rest-api-flask/requirements-dev.txt
make test
```

The [root Makefile](Makefile) delegates to the working API. For containers, follow the [local setup](curso-devops/rest-api-flask/README.md#run-with-docker-compose) first. For the Nginx outage, follow the [incident guide](labs/01-http-outage/README.md).

## Repository guide

| Path | Role |
| --- | --- |
| [labs/01-http-outage](labs/01-http-outage/) | Standalone Compose file and recovery procedure. |
| [curso-devops/rest-api-flask](curso-devops/rest-api-flask/) | Active course adaptation. Make changes and run tests here. |
| [curso-devops/projeto_full](curso-devops/projeto_full/) | Course reference for comparison, with the [original MIT notice](curso-devops/projeto_full/LICENSE). Excluded from default test discovery. |
| [curso-devops/reference](curso-devops/reference/) | Archived dependency list from the course bundle. |

## Roadmap

The [tracking issue](https://github.com/telicoscience/devops-labs-docker-k8s/issues/1) holds the acceptance criteria and dependencies. The numbers below are GitHub issue numbers.

| Workstream | Current state | Issues |
| --- | --- | --- |
| API and automation | Local tests and Compose configuration available. Authentication, readiness checks and active CI remain open. | [#2](https://github.com/telicoscience/devops-labs-docker-k8s/issues/2)–[#5](https://github.com/telicoscience/devops-labs-docker-k8s/issues/5) |
| Delivery and orchestration | Planned image scanning, GHCR releases and local Kubernetes. | [#6](https://github.com/telicoscience/devops-labs-docker-k8s/issues/6)–[#9](https://github.com/telicoscience/devops-labs-docker-k8s/issues/9) |
| Operations | Planned metrics, logging, Terraform and Ansible. | [#10](https://github.com/telicoscience/devops-labs-docker-k8s/issues/10)–[#13](https://github.com/telicoscience/devops-labs-docker-k8s/issues/13) |
| Recovery | Planned end-to-end incident drill with a measured recovery report. | [#14](https://github.com/telicoscience/devops-labs-docker-k8s/issues/14) |

The [Vercel workflow](curso-devops/rest-api-flask/examples/vercel-workflow.yml) is a historical example. This repository has no active deployment workflow.

## Related work

[EduTrack](https://github.com/telicoscience/EduTrack-Microservices) uses [Compose](https://github.com/telicoscience/EduTrack-Microservices/blob/main/docker-compose.yml) to run PostgreSQL databases and RabbitMQ locally. Its [messaging design](https://github.com/telicoscience/EduTrack-Microservices/blob/main/docs/messaging-and-notifications.md) explores how a consumer recovers when it cannot process a notification.

[Télico Oliveira](https://github.com/telicoscience) · [Portfolio](https://telicooliveira.com.br)
