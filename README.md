# Granola integration for Port

This standalone [Port Ocean](https://ocean.getport.io/) integration imports
Granola meeting notes and folders into Port.

It supports:

- full sync for notes and folders;
- optional note transcripts;
- note filters for creation time, update time, and folder;
- signed live events for generated, regenerated, edited, and shared notes;
- Granola API rate limits and retry responses;
- multi-platform Docker images published on version tag pushes.

## Requirements

- A Port account and Port API credentials.
- A Granola Business or Enterprise workspace.
- A Granola API key with access to the required notes and folders.
- Docker, if you use the container deployment.

Granola API keys can have personal or public access. The integration only
imports data that the key can access.

## Run with Docker

Create a `.env` file from `.env.example`. Set these required values:

```dotenv
OCEAN__PORT__CLIENT_ID=<port_client_id>
OCEAN__PORT__CLIENT_SECRET=<port_client_secret>
OCEAN__INTEGRATION__CONFIG__GRANOLA_API_KEY=<granola_api_key>
```

Build and run the image from the repository root:

```bash
docker build \
  --build-arg BUILD_CONTEXT=. \
  --build-arg INTEGRATION_VERSION=0.1.0 \
  -t granola-integration:0.1.0 .

docker run --rm --env-file .env -p 8000:8000 granola-integration:0.1.0
```

The integration reads the default resources from
`.port/resources/port-app-config.yml`.

## Configure live events

Full sync works without a webhook. Complete these steps to enable live note
updates:

1. Deploy the integration on a public HTTPS host.
2. Set `OCEAN__INTEGRATION__CONFIG__APP_HOST` to that host.
3. Create a Granola webhook with this endpoint:
   `https://<app-host>/integration/webhook`.
4. Subscribe to `note.generated`, `note.regenerated`, `note.edited`, and
   `note.access_granted`.
5. Copy the signing secret that Granola returns when it creates the webhook.
6. Set `OCEAN__INTEGRATION__CONFIG__WEBHOOK_SIGNING_SECRET` to that value.
7. Restart the integration.

The integration checks the Standard Webhooks signature against the unmodified
request body. It also rejects messages with a timestamp difference greater than
five minutes. It does not accept unsigned webhook requests.

Granola does not send a note deletion event. Deletions are therefore handled by
the next full sync and Port deletion policy.

## Configure resources

The default mapping creates `granolaFolder` and `granolaNote` blueprints. The
note selector supports these optional settings:

```yaml
selector:
  query: "true"
  pageSize: 30
  createdBefore: null
  createdAfter: null
  updatedAfter: null
  folderId: null
  includeTranscript: false
```

`pageSize` must be from 1 through 30. Transcript retrieval makes one additional
request for each note, so enable it only when Port needs the transcript.

## Develop

This repository is standalone. The Ocean source repository is not required for
normal installation, tests, or Docker builds.

Use Python 3.12 or 3.13 and Poetry.

```bash
poetry install
make lint
make test
```

To use a local Ocean checkout during development:

```bash
make local-core OCEAN_CORE_PATH=/path/to/ocean
```

## Publish an image

Push a semantic version tag, such as `v0.1.0`. The GitHub Actions workflow
checks that the tag matches the version in `pyproject.toml`. It then publishes
the `linux/amd64` and `linux/arm64` image to:

```text
ghcr.io/<repository-owner>/granola-integration
```

The workflow publishes semantic version tags and `latest` for a stable release.
