# Perfect Library Deployment Plan

**Goal:** Fork the official Jellyfin source and deploy a local media library reading the existing Perfect directory without changing source media.

**Architecture:** Keep the upstream source checkout and deploy the official Jellyfin 10.11.11 image using Docker Compose. Mount media read-only; persist runtime state outside Git. Use local NFO/images, with all remote metadata providers disabled.

**Tech Stack:** Jellyfin 10.11.11, Docker Compose on OrbStack, Jellyfin HTTP API.

## Constraints

- Bind HTTP only to 127.0.0.1:8097; reserve host port 8096 for the existing Emby service.
- Never commit credentials, media inventories, remote stream URLs, or runtime state.
- Preserve existing services and media. No GPU transcoding on macOS Docker.
- GitHub fork requires the user's valid GitHub authentication.

## Steps

- [x] Inspect environment, media formats, stream hosts, and upstream documentation.
- [x] Clone official source into the empty workspace.
- [x] Prepare `deployment/perfect/compose.yaml`, `.env.example`, `.gitignore`, and usage documentation.
- [x] Validate with `docker compose config --quiet`, pull the pinned image, and start the service.
- [x] Initialize a password-protected administrator through the startup API; keep credentials in ignored `data/` with mode 0600.
- [x] Create a movies library for `/media/perfect`, disable online providers and media writes, and trigger scanning.
- [x] Verify health, read-only mount, incremental item count, local metadata/images, and a bounded remote stream probe. Report playback limits accurately.
- [x] After GitHub authentication is restored, create the fork and set origin/upstream remotes.

## Verification notes

Compose validation passed. The pinned container reports healthy; only the loopback port is published and the media mount reports writable=false. The administrator credential file has mode 0600 and all runtime files are ignored by Git. The initial scan runs asynchronously. Read-only STRM range probes returned successful partial content for several samples; one media-origin request returned HTTP 500. This does not establish that all media are playable. Some pre-existing NFO image references are invalid, and a small number of image blurhash operations failed; sampled library items nevertheless loaded local images and descriptions. No source media was modified.
