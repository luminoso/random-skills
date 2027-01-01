---
name: linuxserver-dockerfiles
description: Use when writing a new Dockerfile or container image for one of the user's own projects, when adding a service, settings or a data folder to such an image, or when an image built on a linuxserver.io base starts without its app, ignores PUID and PGID, or has permission errors in /config.
license: AGPL-3.0-only
---

# Dockerfiles in the linuxserver.io layout

New images follow linuxserver.io: their base image, a `root/` folder copied over `/`, s6 services, the app run as user `abc`, and all state in `/config`. The base already handles `PUID`, `PGID`, `UMASK`, `TZ`, `FILE__` secrets, custom scripts and Docker mods, so never write those again.

Existing images keep their layout unless the user asks for a change. A complete real example is https://github.com/luminoso/ribalta: Node on Alpine, with a build stage.

## Files

```
Dockerfile
.dockerignore
root/etc/s6-overlay/
  s6-rc.d/init-adduser/branding                        text shown at start
  s6-rc.d/init-<app>-config/{type,up,run}              oneshot: prepares /config
  s6-rc.d/init-<app>-config/dependencies.d/init-config          empty
  s6-rc.d/init-config-end/dependencies.d/init-<app>-config      empty
  s6-rc.d/svc-<app>/{type,run,notification-fd}         longrun: the app
  s6-rc.d/svc-<app>/dependencies.d/init-services       empty
  <bundle>/contents.d/{init-<app>-config,svc-<app>}    empty, registers both
```

**`<bundle>` depends on the base.** With the wrong one, the container starts but the app never does. Alpine 3.25 uses `user-bundles.d/user`. Alpine 3.24 and older, Debian trixie and Ubuntu noble use `s6-rc.d/user`. For any other base, look:
`docker run --rm --entrypoint ls <base image> /etc/s6-overlay/user-bundles.d`. If the folder exists, use it.

## Dockerfile

```dockerfile
# syntax=docker/dockerfile:1

FROM ghcr.io/linuxserver/baseimage-alpine:3.25

# set version label
ARG BUILD_DATE
ARG VERSION
LABEL build_version="Notes version:- ${VERSION} Build-date:- ${BUILD_DATE}"
LABEL maintainer="<GitHub user>"

# environment settings
ENV \
  LSIO_FIRST_PARTY="false" \
  TZ="Etc/UTC" \
  PYTHONUNBUFFERED="1"

COPY requirements.txt /tmp/requirements.txt

RUN \
  echo "**** install runtime packages ****" && \
  apk add --no-cache \
    python3 && \
  echo "**** install python packages ****" && \
  python3 -m venv /lsiopy && \
  pip install --no-cache-dir -r \
    /tmp/requirements.txt && \
  echo "**** cleanup ****" && \
  rm -rf \
    /tmp/*

# copy the app
COPY app/ /app/notes/

# add local files
COPY root/ /

HEALTHCHECK --interval=30s --timeout=5s --start-period=30s \
  CMD curl -fsS -o /dev/null http://localhost:8080/healthz

# ports and volumes
EXPOSE 8080
VOLUME /config
```

- Keep this order of sections. Use one `RUN` chain with `&& \`, two spaces of indentation, an `echo "**** step ****"` before each step and a cleanup step last.
- One package per line, in alphabetical order. Packages needed only to build go in `apk add --no-cache --virtual=build-dependencies` and are removed in the same `RUN` with `apk del --purge build-dependencies`.
- Code that must be compiled or bundled gets its own first stage, `FROM --platform=$BUILDPLATFORM <image> AS build`, and only the result is copied.
- Alpine is the default. Use `baseimage-debian:trixie` when a dependency has no Alpine build, and say so in a comment. There it is `apt-get install -y --no-install-recommends`, and cleanup also removes `/var/lib/apt/lists/*` and `/var/tmp/*`.
- Pin the base to a release, never `latest` or `edge`.
- No `USER`, `ENTRYPOINT` or `CMD`. The base starts as root, sets up `abc`, and the service drops to it.
- `HEALTHCHECK` is a deliberate difference from linuxserver.io, which doesn't use one. `curl` and `nc` are in the base.
- Listen on a port above 1024, because `abc` can't open lower ones everywhere.

## Services

Create the `root/` tree with this, then edit the two `run` files:

```bash
app=notes; bundle=user-bundles.d/user   # see "Files" for the other bundle
cd root/etc/s6-overlay 2>/dev/null || { mkdir -p root/etc/s6-overlay && cd root/etc/s6-overlay; }
mkdir -p s6-rc.d/{init-adduser,init-config-end/dependencies.d,init-$app-config/dependencies.d,svc-$app/dependencies.d} $bundle/contents.d
touch s6-rc.d/init-$app-config/dependencies.d/init-config s6-rc.d/init-config-end/dependencies.d/init-$app-config \
  s6-rc.d/svc-$app/dependencies.d/init-services $bundle/contents.d/{init-$app-config,svc-$app}
echo oneshot > s6-rc.d/init-$app-config/type
echo "/etc/s6-overlay/s6-rc.d/init-$app-config/run" > s6-rc.d/init-$app-config/up
echo longrun > s6-rc.d/svc-$app/type
echo 3 > s6-rc.d/svc-$app/notification-fd
cat > s6-rc.d/init-adduser/branding <<END
───────────────────────────────────────

  $app

  Built on a linuxserver.io base image, and not
  associated with linuxserver.io.

───────────────────────────────────────
END
cat > s6-rc.d/init-$app-config/run <<'END'
#!/usr/bin/with-contenv bash
# shellcheck shell=bash

# permissions
if [[ -z ${LSIO_NON_ROOT_USER} ]]; then
    lsiown -R abc:abc \
        /config
fi
END
cat > s6-rc.d/svc-$app/run <<'END'
#!/usr/bin/with-contenv bash
# shellcheck shell=bash

if [[ -z ${LSIO_NON_ROOT_USER} ]]; then
    exec \
        s6-notifyoncheck -d -n 300 -w 1000 -c "nc -z localhost 8080" \
            cd /app/notes s6-setuidgid abc python3 server.py
else
    exec \
        s6-notifyoncheck -d -n 300 -w 1000 -c "nc -z localhost 8080" \
            cd /app/notes python3 server.py
fi
END
chmod 755 s6-rc.d/*/run
```

- `exec` the app, so s6 can restart and stop it.
- Keep `cd` after `s6-notifyoncheck`, as above. With a `cd` on a line before it, the service fails with `unable to read ./notification-fd` and restarts forever.
- Use `lsiown`, not `chown`. Never run it with `-R` on media or downloads, because it makes every start slow.
- Put a default config in `root/defaults/` and copy it to `/config` only if the file isn't there. Never overwrite a user's file.
- Add an environment variable only for what the app can't take from its own config. Document it in the README and in `.env.example`.
- Other commands a person runs by hand go in `root/usr/local/bin/`, and use `s6-setuidgid abc` too.

## How it runs

| Mode | Compose | What to know |
|---|---|---|
| Normal | `PUID`, `PGID` | init is root, the app is `abc`. Works with `no-new-privileges:true` |
| Non-root | `user: 1000:1000`, and with `no-new-privileges` also `tmpfs: /run:uid=1000,gid=1000,exec` | `PUID` and `PGID` do nothing, mods don't run, and the folder behind `/config` must already belong to that user |
| Read-only | `read_only: true` and `tmpfs: /run:exec`, often `/tmp` too | the app runs as user 911, whatever `PUID` says |

Use the normal mode unless the user asks for another. Say that a mode works only after running it.

## Check before you say it works

1. `shellcheck` on every `run` file.
2. Build it, then run it with `PUID=1000`, `PGID=1000` and a fresh `/config`.
3. The log shows `[ls.io-init] done.`, the health check turns healthy, the app's process belongs to 1000, and so do the files in `/config`.
4. Restart it with the same `/config`.
5. `docker stop` ends within a few seconds. If it takes 10, the app isn't getting the stop signal.

If the `omv-stacks` skill is installed, use it for the compose file on the home server.

Sources: https://docs.linuxserver.io/misc/non-root/, https://docs.linuxserver.io/misc/read-only/ and `AGENTS.md` in any linuxserver image repository, such as https://github.com/linuxserver/docker-bazarr. The `Dockerfile` in their docker-documentation repository only builds their website and has no services, so it isn't the model to copy.
