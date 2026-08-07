# Granola API evidence

This file records the official API behavior used by the integration. The links
were checked on 2026-08-07.

## Authentication and limits

- Base URL: `https://public-api.granola.ai`
- Authentication: Bearer API key
- Availability: Business and Enterprise plans
- Access: personal or public API-key scope
- Limit: 25 requests in five seconds and 300 requests in one minute

Source: [Granola API introduction](https://docs.granola.ai/introduction)

## Notes

- List: `GET /v1/notes`
- Detail: `GET /v1/notes/{note_id}`
- Transcript: add `include=transcript` to the detail request
- Pagination: `notes`, `hasMore`, and `cursor`
- Page size: from 1 through 30
- Filters: `created_before`, `created_after`, `updated_after`, and `folder_id`

Sources:
[List notes](https://docs.granola.ai/api-reference/list-notes) and
[Get note](https://docs.granola.ai/api-reference/get-note).

The list response does not contain all documented note fields. The exporter
gets each note by ID. This supplies complete data and supports transcripts.

## Folders

- List: `GET /v1/folders`
- Pagination: `folders`, `hasMore`, and `cursor`
- Page size: from 1 through 30
- No Get Folder endpoint is documented.

Source: [List folders](https://docs.granola.ai/api-reference/list-folders)

## Webhooks

- Events: `note.generated`, `note.regenerated`, `note.edited`, and
  `note.access_granted`
- Required payload data: `event_id`, `event_type`, `note_id`, and `occurred_at`
- Headers: `webhook-id`, `webhook-timestamp`, and `webhook-signature`
- Signature: HMAC-SHA256 over `<id>.<timestamp>.<raw-body>`
- Key: base64 decode the signing secret content after `whsec_`
- Response target: 15 seconds
- No note deletion event is documented.

Source: [Granola webhooks](https://docs.granola.ai/webhooks)
