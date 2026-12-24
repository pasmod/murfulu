# Deploying Murfulu to a server

The whole system in Docker, behind one password, with automatic HTTPS. Written
2026-08-17 for `murfulu.mosaic-hub.de`, following the pattern mosaic-studio
already uses on the same domain.

**Read [What this publishes](#7-what-this-publishes) before opening it to
anyone.** Murfulu's own licence is settled and deliberately does not reach the
corpus; Ganjoor's terms are settled too, and they settle *against* publishing.
The password is not a placeholder.

---

## 0. Where production runs (since 2026-10-27)

**On a rented VPS shared with Sokhan, since 2026-10-27.** Ubuntu 24.04 →
Docker Engine; compose project **`murfulu`** from `docker-compose.prod.yml` +
`docker-compose.server.yml`, code and data in the SSH user's `~/murfulu`. The
tunnel connector runs there as the container `murfulu_cloudflared` — the same
tunnel as before, so the hostname needed no DNS change. Sokhan's stack on the
same machine is compose project `mana`; nothing in this repository touches it,
and nothing here publishes a host port. The host's base (user, firewall,
updates, swap, Docker) is Sokhan's set-up and is not repeated here.

**The fallback is the previous host** that served production from 2026-10-17
to 2026-10-27 (Ubuntu in WSL, Docker Engine, the same compose project). Its
stack keeps running with corpus v12–v14 and its connector `murfulu_cloudflared`
**stopped, not removed**, so a rollback is one command. Before that, from
2026-08-17, the Mac served the site; its stack is still there and is the
fallback only when no fallback host is configured.

**Which machines those are stays out of the repository.** Three local files,
each copied from the `*.example` beside it and gitignored, hold everything
specific to the hosts:

| file | holds |
|---|---|
| `deploy/host.env` | `MURFULU_SSH_HOST`, the production `Host` in `deploy/ssh_config`; `MURFULU_REMOTE_DIR`, the checkout there (default `murfulu`, relative to the SSH user's home); and `MURFULU_FALLBACK_SSH_HOST` / `MURFULU_FALLBACK_REMOTE_DIR`, the machine that served before. Unset, the fallback is the Mac. |
| `deploy/ssh_config` | each host's address, user and port |
| `deploy/cloudflared/config.yml` | the tunnel id and the name of its credentials file. `deploy` carries it to the server; `tunnel` copies the credentials JSON from `~/.cloudflared/` |

A fresh clone has none of them, and `deploy/server.sh` names the one that is
missing rather than guessing. `deploy/host.previous.env` (also gitignored)
keeps the settings from when the previous host was production, with no fallback.

Everything is `deploy/server.sh`, run on the Mac from the repo root, over SSH,
from a network that reaches both hosts (the previous one only over a VPN):

| | |
|---|---|
| `deploy` | rsync the working tree, rebuild and restart the app — **the normal deploy**. Never starts the tunnel. Never carries `.denylist` or the host files. |
| `check` | on the server, not public: health, served corpus version, `generate پر`, L16, Caddy's 401. Exits 1 on any failure. |
| `counts` | ES document counts and Postgres rows + per-table checksum, fallback vs server |
| `corpus vN` | snapshot of the three `*-vN` indices (and `passages`, only if the server lacks it) on the fallback into a repository of its own (`/snapshots/release-vN`, `…-with-passages`), streamed through the Mac into the server's `es_snapshots` volume and restored, counts compared by index name. **No alias moves since 2026-11-12: `release` serves it.** How v14 reached the VPS. |
| `corpus-mac vN` | the same with the Mac's own stack as the source, for a version built on the Mac (v15 on, ENGINEERING) |
| `release v14 [lexicon-20261012]` | serve a corpus version already on the server: all three aliases in one request, the version paths (and the lexicon) in the server `.env`, the api recreated. |
| `data` | rsync exactly the files `deploy/server.env.example` names (`MURFULU_*_PATH`) from the Mac — keep it in step with the server `.env` |
| `env`, `tunnel` | once: the server `.env` (Postgres password generated there; the site login copied unread from the fallback's `.env`, so the same password works) and the tunnel credentials |
| `db`, `db-back` | copy the Postgres database fallback → server, or back, and compare |
| `cutover` / `rollback` | switch which machine serves the site, below |
| `backups` | install the nightly database backup on the server (cron, 03:40) and run it once — safe to re-run after a change to `deploy/backup-db.sh` |
| `pull-backups` | copy those backups to the Mac; exits 1 when the newest is over 2 days old |
| `document FILE --slug …` | load a Word file as a document to write in, dry run without `--apply` (§49) |
| `document-export` | which documents there are, or what was written in one: `NAME --as changes`, `md` or `docx` |
| `migrate`, `ps`, `logs` | as named |

**Database backups, since 2026-12-23.** `deploy/backup-db.sh` runs on the
server every night at 03:40: one `pg_dump` of the whole store into
`~/backups/murfulu/YYYY-MM-DD.dump`, read back in full before it counts, 14
days kept, log in `backup.log` beside it. The Mac copies them once a day
(`pull-backups`, into `~/Backups/murfulu/`) and keeps every day it has. The
dumps hold the users table: both folders are readable by their owner only.
Before that the store was dumped by hand before a deploy, on the server alone.
The corpus, the lexicon and the reading model are built from the repository and
the Mac's files and are not in the dump.

To restore one, on the server from `~/murfulu` — it replaces the store:

```bash
docker exec -i murfulu-db-1 sh -c 'pg_restore -U "$POSTGRES_USER" -d "$POSTGRES_DB" --clean --if-exists --no-owner --no-privileges --single-transaction' < ~/backups/murfulu/YYYY-MM-DD.dump
```

**The move to the VPS, 2026-10-27, as run:** `env`, `tunnel`, `data`,
`deploy` (3 min 21 s, images built there), `corpus v14` (below), `db`,
`check`, `counts`, `cutover`. The fallback's `.env` and the server's differ
only in the generated Postgres password. The code deployed was `main`, which
differed from the previous host's only in docs and one anonymised file name.

**`corpus` over a remote link is a copy, and it is timed by the slowest hop.**
v14 on 2026-10-27, previous host → Mac (VPN) → VPS: snapshot 72 s on the previous host,
2.8 GB copied at **~3.7 MB/s** (the VPN; Mac → VPS measured ~6.5 MB/s), restore
under a minute — **14 min 14 s in all**, with the previous host serving throughout.
v12 on 2026-10-17, Mac → previous host: ~2.9 GB in ~55 minutes at ~0.8 MB/s. While
`docker cp` runs, `docker exec` into the server's Elasticsearch container
blocks, so watch progress from the host: `sudo du -sh
/var/lib/docker/volumes/murfulu_es_snapshots/_data`. **Counts after the move,
previous host = VPS:** passages 1,427,460 (`_count`; 19,556,734 Lucene docs with
the nested ones), documents 133,148, word_types 411,190, derivations 1,844,043;
Postgres identical row for row and by checksum (195 rules, 26 questions, one
ruling, 10 feedback). **Building v14 on the VPS instead was not the faster
path:** it still needs `passages` (2 GB) copied, plus a 15-minute build and a
comparison to show the rebuild equals what is served; the snapshot is that
equality by construction.

**Memory: murfulu stays under 5 GB on a 16 GB machine Sokhan also uses.**
Every service has a `mem_limit` in `docker-compose.server.yml` (Elasticsearch
3 GB, api 1 GB, db 512 MB, web, caddy and cloudflared 128 MB each: 4.9 GB in
all). Elasticsearch's heap is **1 GB, not 2**: after 9.6 days serving v14 on
the previous host the 1 GB heap was 28% used with no old-generation collection,
and a 2 GB heap tried on the VPS left 2.5 GiB anonymous memory and only
~0.5 GB of the 3 GB for Lucene's page cache over a 2 GB `passages`. Measured
after the cutover (`docker stats`): murfulu ~1.9 GiB (Elasticsearch 1.54 GiB,
api 266 MiB, the rest under 50 MiB each), Sokhan ~6.9 GiB (Qdrant 5.8 GiB of
it), `free`: 3.5 GB used, 12.2 GB available, no swap in use, no OOM kill.

**Only one connector at a time.** Two connectors on one tunnel are load-balanced
by Cloudflare, which here would mean two databases answering in turn.
`cutover` runs `check` first and stops unless it passes, then stops the
fallback's connector (`compose stop cloudflared` on the fallback host; with the
Mac as fallback it parks the LaunchAgent `com.cloudflared.murfulu` in
`~/Library/LaunchAgents/disabled/`), copies the database once more now that
nothing can write there, and starts `murfulu_cloudflared` on the server. The
2026-10-27 cutover took 32 s; `cloudflared tunnel info murfulu` afterwards
listed exactly one connector, from the VPS.

**Rollback is one command: `deploy/server.sh rollback`** — stops the server's
connector and starts the previous host's again (`compose start cloudflared`; with
the Mac as fallback, moves the LaunchAgent back). Rulings, feedback or
proposals written on the server since the cutover exist only there:
`deploy/server.sh db-back` copies the database back to the fallback (run it
before or right after the rollback). To make the previous host production again in
the script's eyes as well, `cp deploy/host.previous.env deploy/host.env`.

**Autostart.** On the VPS systemd starts Docker, and Docker starts every
container with a restart policy — `restart: always` for the app,
`unless-stopped` for the connector, so a connector stopped by `rollback` or
`cutover` stays stopped across a reboot. The previous host's stack depends on
Sokhan's Windows task «Sokhan WSL», which boots WSL at startup and logon with
the user's stored Windows password; after a password change it fails until
the password is re-entered (`Set-ScheduledTask -TaskName 'Sokhan WSL' -User
<user> -Password <new>`, admin), and until then the fallback only comes back
after a login.

**Corpus versions are built on the server since v13** (2026-10-18, ENGINEERING
"Building a corpus version"): 16 minutes in a one-shot container, against
v12's 58 minutes of copying. **Serving v15 since 2026-11-12** — karbon 1.3.2's
lexicon (`lexicon-20261111`), built on the Mac and moved by snapshot (§9). Before
it, v14 from 2026-10-18 (v13 plus the function-word rule,
`data/compare-v13-v14.md`) with karbon 1.2.0's lexicon (`lexicon-20261012`).
**The VPS holds v14 and v15** (and `passages`); v12 and v13
stay on the previous host with their `.env` backups (`~/murfulu/.env.bak-v13-20261018`,
`.env.bak-v12-20261018`), so returning to an earlier corpus version is a
rollback to the previous host followed by `release v13 lexicon-20261012` there (with
`deploy/host.previous.env` as `host.env`) — the code keeps applying the
function-word list to live lookups, so a full return to v13 also needs the code
reverted and `deploy`. **A build on the VPS must fit the shared memory**: the
7 GB cap the previous host's builds ran with does not (OPEN_QUESTIONS).
`docker compose -f docker-compose.prod.yml` on the Mac still targets the Mac's
stack, which has not been production since 2026-10-17.

---

## 1. What you are deploying

Five containers, from `docker-compose.prod.yml`:

```
  reader ──https──▶ caddy  │  murfulu.mosaic-hub.de  →  web:80
                    (TLS +  │                            └─ /api → api:8000
                  password) │
                            db (postgres)      elasticsearch
```

| Container | Role | Reachable from outside? |
|---|---|---|
| `caddy` | HTTPS, Let's Encrypt, the password wall | **Yes** — 80 and 443, the only door |
| `web` | The React app on nginx; proxies `/api` to the API | No |
| `api` | FastAPI: rules, generation, search, questions | No |
| `db` | Postgres — rules, questions, rulings, feedback | No |
| `elasticsearch` | The corpus and the derivations | No |

**Nothing but Caddy publishes a port, and that is the point.** The development
file puts Postgres on 5432 and Elasticsearch on 9200 so a laptop is workable.
Elasticsearch runs with security disabled; on a server a published 9200 is the
whole corpus, writable, to anyone who finds the IP.

---

## 2. What the server needs

| | |
|---|---|
| OS | Linux with Docker and the Compose plugin |
| Ports | 80 and 443 open — Caddy needs both, 80 for the certificate challenge |
| RAM | **4 GB**, and Elasticsearch is nearly all of it |
| Disk | **~8 GB** for the data, plus images |
| DNS | `murfulu.mosaic-hub.de` → the server's public IP, **before** the first start |

Measured, so the disk figure is not a guess:

| | |
|---|---|
| `passages` index | 2.2 GB |
| one corpus version's `derivations` | ~440 MB |
| `documents` and `word_types` | ~250 MB |
| the lexicon and the score artefacts | 93 MB |

Eleven corpus versions are on the development machine. **Ship one.** Only the
version the app is configured for is served; the rest are history and belong on
the laptop that built them.

---

## 3. Configure

```bash
cp .env.example .env
```

Everything above the *Server only* line is what a laptop already needs. Below
it, four settings:

| | |
|---|---|
| `MURFULU_DOMAIN` | the subdomain Caddy answers on and asks for a certificate for |
| `MURFULU_SITE_USER` | who the password belongs to |
| `MURFULU_SITE_PASSWORD_HASH` | a bcrypt hash, **never the password** |
| `MURFULU_DATA_DIR` | where the lexicon and artefacts live on the server |

The hash:

```bash
docker run --rm caddy:2.9.1-alpine caddy hash-password --plaintext 'the-password'
```

Set `POSTGRES_PASSWORD` to something that is not `change-me`, and
`ES_JAVA_OPTS` to `-Xms2g -Xmx2g` if the server has the room.

---

## 4. Get the data there

The app will start without any of this and say so on every screen rather than
showing zeros — but it will have nothing to show. Two things move:

**The lexicon and the measured artefacts**, into `MURFULU_DATA_DIR`:

```bash
rsync -av data/ server:/srv/murfulu/data/
```

**The corpus indices.** Re-ingesting on the server needs the Ganjoor dump and
hours of compute, and the dump does not belong on that server — so the corpus
moves as a snapshot.

**Both compose files declare `path.repo: /snapshots` and an `es_snapshots`
volume.** They did not until 2026-08-17, and without it Elasticsearch refuses to
register any `fs` repository at all — *"location doesn't match any of the
locations specified by path.repo because this setting is empty"*. The version of
this section written the same morning began with a command that could not run.
It is a separate volume from `es_data` so a snapshot survives the cluster being
wiped and rebuilt, which is exactly when it is wanted.

```bash
# on the laptop, with the dev stack running. The volume is created by Docker
# as root and Elasticsearch runs as uid 1000, so it needs an owner once.
docker compose exec -u root elasticsearch chown -R elasticsearch:root /snapshots

curl -X PUT "localhost:9200/_snapshot/out" -H 'content-type: application/json' \
  -d '{"type":"fs","settings":{"location":"/snapshots"}}'
curl -X PUT "localhost:9200/_snapshot/out/v11?wait_for_completion=true" \
  -H 'content-type: application/json' \
  -d '{"indices":"passages,documents-v11,word_types-v11,derivations-v11"}'
```

Measured on v11: **72 seconds, 2.8 GB, 4 of 4 shards**. Move that directory into
the server's `es_snapshots` volume, register the same repository there, and
restore.

**Check the numbers afterwards against `data/corpus_report-v11.json`** —
133,148 documents and 25,497,189 words — the same check a rebuild gets, because
a half-restored index looks exactly like a small corpus.

---

## 4b. Publishing it: a Cloudflare Tunnel, not a public IP

**How the sibling apps on this domain are actually published**, and it is worth
knowing before provisioning a server: `sokhan.mosaic-hub.de` runs from a
workstation and reaches the internet through a Cloudflare Tunnel —
`mosaic/mana/start-prod.sh` brings the stack up and then runs `cloudflared`.
There is no remote host and no SSH.

That changes three things and none of them is a downgrade:

| | server | tunnel |
|---|---|---|
| TLS | Caddy, from Let's Encrypt | Cloudflare, at its edge |
| DNS | an A record you create first | a CNAME `cloudflared` creates |
| port 80/443 | open to the internet | **not open at all** |

**The site address carries its scheme for exactly this reason.** Behind a
tunnel Cloudflare forwards plain HTTP, so Caddy must not ask Let's Encrypt for
a certificate it could never validate:

```bash
MURFULU_SITE_ADDRESS=http://murfulu.mosaic-hub.de   # tunnel
MURFULU_SITE_ADDRESS=murfulu.mosaic-hub.de          # server, auto-HTTPS
MURFULU_BIND=127.0.0.1                              # tunnel: loopback only
MURFULU_BIND=0.0.0.0                                # server: the real address
```

**`MURFULU_BIND` is the one that matters on a laptop.** Publishing Caddy on
`0.0.0.0:80` from a workstation offers the corpus to everything on the same
wifi as well as to `cloudflared`. It defaults to `127.0.0.1`, so the tunnel is
the only route in and the password wall is the only door.

Then, once `MURFULU_SITE_PASSWORD_HASH` is set — **not before**, see §7:

```bash
cloudflared tunnel create murfulu                    # once
cloudflared tunnel route dns murfulu murfulu.mosaic-hub.de
cat > ~/.cloudflared/config-murfulu.yml <<'YAML'
tunnel: <the id printed above>
credentials-file: /Users/you/.cloudflared/<that-id>.json
protocol: http2
ingress:
  - hostname: murfulu.mosaic-hub.de
    service: http://localhost:80
  - service: http_status:404
YAML
cloudflared tunnel --config ~/.cloudflared/config-murfulu.yml run
```

**A tunnel with no wall behind it publishes everything §7 says must not be
published**, and it does it the moment it connects. Set the hash first.

## 5. Start

```bash
docker compose -f docker-compose.prod.yml up -d --build
docker compose -f docker-compose.prod.yml run --rm api alembic upgrade head
```

The schema is built by migration, never by hand.

**Nothing else to set up.** There used to be a step here giving the linguist an
account, because passing the password wall left him able to look and not to
answer. As of 2026-08-17 there is one account, it makes itself on first use,
and everyone behind the wall may rule, propose and grade. The password you set
above is the only credential anyone needs.

---

## 6. Check it

```bash
docker compose -f docker-compose.prod.yml ps          # all five healthy
curl -o /dev/null -w '%{http_code}\n' https://murfulu.mosaic-hub.de/   # 401
curl -o /dev/null -w '%{http_code}\n' -u user:pass \
  https://murfulu.mosaic-hub.de/                                       # 200
```

**The 401 is the test that matters.** It was checked before this was written,
against the running app: no credentials gives 401 on the site *and* on `/api`,
wrong credentials 401, right credentials 200 and the app.

**Check it by the name it answers to.** The commands above use the public
address, and that is not incidental: Caddy's site block is
`{$MURFULU_SITE_ADDRESS}`, so a request carrying any other Host matches no site
at all and is answered with **200 and an empty body**. From the machine itself
`curl http://localhost/` therefore looks exactly like a wall that has been
taken off. Ask for the name instead:

```bash
curl -o /dev/null -w '%{http_code}\n' -H 'Host: murfulu.mosaic-hub.de' http://localhost/
```

Found 2026-08-20, checking a deploy the quick way.

---

## 7. What this publishes

Behind that password sit **19.5 million lines of Ganjoor poetry** and karbon's
**Dehkhoda-derived lexicon**. Three things are not this project's to give, and
none of them is a coding task:

- **The Ganjoor terms — confirmed, and the answer is no warranty.** Their FAQ,
  asked whether the data are free of copyright, answers «لزوماً خیر!»: no legal
  review has been made, most of the content was typed from published books
  whose own status was never established, and free access is not a licence.
  Their service is GPL-3.0; the poetry is not covered by it. **This one is
  settled and it settles against publishing.**
- **karbon's lexicon.** Mounted read-only, under review with the linguist, and
  its terms are karbon's question rather than this repository's.
- **The expert feedback set.** Judgements about the language, not code, and not
  this project's to hand on.

**Murfulu's own licence is settled** — Apache-2.0 since 2026-08-17, PLAN 8.4 —
and it deliberately does not reach any of the three. See NOTICE.

**So the password is not a placeholder waiting on a decision.** Removing
`basic_auth` from the `Caddyfile` is a one-line edit and it publishes all
three, and the first of them is now known to be unpublishable rather than
merely unchecked.

---

## 8. Later

**Deploy on push.** mosaic-studio builds on every push to main through Jenkins
and reports to `studio.mosaic-hub.de`; the same could be done here. Not set up,
because a research app that rebuilds Elasticsearch on a bad push is worse than
one deployed by hand.

**A real sign-in.** The password wall is a wall, not a door with names on it.
The app already knows who its experts are; what it does not have is a session
the browser carries, which is what would let Caddy check a person instead of a
shared secret. Worth doing if more than a handful of people ever need in.

## 9. The deploy of karbon 1.3.2 and corpus v15 — run 2026-11-12

Everything below was built and checked on the Mac (ENGINEERING, v15;
`data/compare-v14-v15.md`) and **run on the project lead's word on
2026-11-12, in this order, each step clean**: the database was dumped first
(`data/backups/db-before-v15-20261112.dump` on the server — under `data/`,
because `deploy`'s rsync deletes anything else the Mac does not have); the
transfer read 133,148 / 411,670 / 2,949,164 documents on both sides; the
questions load reworded 10, withdrew 3 and deferred 1; `check` passed.

| step | command | what it does |
|---|---|---|
| 0 | `.venv/bin/python tools/fetch_lexicon.py v1.3.2` | on a Mac that lacks it: `data/lexicon-20261111.sqlite` from karbon's release |
| 1 | `deploy/server.sh deploy` | the code: the word-bank groups and names, `/bank`, the deferred question state. It still serves v14 on lexicon 1.2.0 afterwards — the new code reads the old snapshot as before |
| 2 | `deploy/server.sh migrate` | migration 0010 (a question can be deferred) |
| 3 | `deploy/server.sh data` | `deploy/server.env.example` now names `lexicon-20261111.sqlite` and the v15 figures, so exactly those travel |
| 4 | `deploy/server.sh corpus-mac v15` | snapshot of `documents-v15`, `word_types-v15`, `derivations-v15` (≈1.05 GB) on the Mac's stack, streamed to the server and restored; `passages` stays, the server has it; **no alias moves**; counts compared by index name |
| 5 | `deploy/server.sh release v15 lexicon-20261111` | all three aliases and the server `.env` in one step, api recreated. **The rollback is `release v14 lexicon-20261012`**, which works as long as v14's indices, the old lexicon and v14's three JSON figures stay on the server (`data` adds files and removes none) |
| 6 | `deploy/server.sh questions`, then `questions --apply` | the reworked questions into the server's store. On the Mac's store the same load reworded 10, withdrew L13, L17 and L17b, and deferred L26; read the dry run before applying |
| 7 | `deploy/server.sh check`, then the site logged out (401) and in | `/bank` with the twelve groups; a verb on `/build` reading پیشین‌کاربن; `/questions` with ten waiting and L26 under «فعلاً پرسیده نمی‌شود» |

**What v15 costs the server.** Serving: three indices of about 1.05 GB on
disk beside v14's (both kept until v15 has run a while), within the stack's
memory as before. Building: 7.2 GB peak, which is why v15 is built on the Mac
(OPEN_QUESTIONS S35). L26's switch, if it is ever turned on, multiplies the
build about tenfold and needs its own plan first.

**The message to the linguist** points at `/questions`; it goes after step 6.

### If the public address ever changes

Nothing is planned; this is where the address lives, for whoever changes it.
It is `MURFULU_DOMAIN` and `MURFULU_SITE_ADDRESS` in the server `.env`, the
hostname in the tunnel's ingress (`deploy/cloudflared/config.yml`) and its DNS
route (`cloudflared tunnel route dns`), and `MURFULU_SITE` in
`deploy/host.env`, which `check`, `cutover` and `rollback` probe (it defaults
to the current address). `deploy` recreates Caddy when its environment
changes; it never touches the tunnel, so murfulu's own connector,
`murfulu_cloudflared` (§0), is restarted by hand, and no other.

## 10. The deploy of corpus v17 and the reading screen — run 2026-11-14

Built and checked on the Mac (ENGINEERING, v17; `data/compare-v16-v17.md`) and
**run on the project lead's word on 2026-11-14, in this order, each step
clean**. No migration: a wrong reading goes to the existing feedback store.

| step | command | what it did |
|---|---|---|
| 1 | `deploy/server.sh deploy` | the code: `/texts`, the units, citations naming their unit. It read v16 meanwhile, which has no units: one unit per line |
| 2 | `deploy/server.sh data` | `deploy/server.env.example` names v17's three figures, so exactly those travelled |
| 3 | `deploy/server.sh corpus-mac v17` | 133,142 / 411,709 / 2,949,164 documents on both sides; no alias moved |
| 4 | `deploy/server.sh release v17 lexicon-20261111` | aliases and server `.env`, api recreated. **The rollback is `release v16 lexicon-20261111`**; v16's indices and figures stay on the server |
| 5 | `deploy/server.sh questions` | dry run: 12 unchanged, nothing to apply |
| 6 | `deploy/server.sh check` | all checks passed, corpus v17; inside the api container `/texts` finds Hafez's ghazal 3 (9 couplets) and the Golestan's preface (120 units, couplet and prose) |

## 11. The deploy of the full evidence list — run 2026-11-14

The word page's «همهٔ شواهد» (`/evidence`, DECISIONS 2026-11-14) went out on
the project lead's word the same day. Code only: no migration, no data, no
corpus change, so the rollback is `deploy` from `874f7be`.

| step | command | what it did |
|---|---|---|
| 1 | `deploy/server.sh deploy` | api and web rebuilt and recreated, both healthy |
| 2 | `deploy/server.sh check` | all checks passed, corpus v17, the site answers 401 logged out |
| 3 | `/evidence` inside the api container | رفتند 1,143 texts (436 ms, first request), و 101,972 texts (101 ms), روشنا 21 texts and 22 lines (223 ms), رفتند narrowed to one author 58 texts and 61 lines (1.0 s, lines counted) |
| 4 | the served bundle | the web container's assets carry «همهٔ شواهد» |

The page itself was not viewed logged in on the server.

## 12. The deploy of the verses on the build screen and the start page's cache header — run 2026-11-14

The build screen's «پیکره» panel now quotes three voices and opens every text
in place (DECISIONS 2026-11-14), and nginx sends index.html with
`Cache-Control: no-cache`. Code only, on the project lead's word the same day;
the rollback is `deploy` from `7c71839`. Run from a separate worktree on
`510080a`, because the main checkout held other work in progress; the host
files were copied there, and a dry run of the copy showed only this change's
files differing on the server.

| step | command | what it did |
|---|---|---|
| 1 | `deploy/server.sh deploy` | api and web rebuilt and recreated, both healthy |
| 2 | `deploy/server.sh check` | all checks passed, corpus v17, the site answers 401 logged out |
| 3 | `/evidence?voices=1` inside the api container | بسمان: 2 texts, two authors (61 ms); بنده: 8,656 texts, one text per author (206 ms) |
| 4 | the web container | `/` answers `Cache-Control: no-cache`; the served bundle carries «نشان دادن همهٔ شواهد» |

The page itself was not viewed logged in on the server.

## 13. The deploy of the linguist's corrected rules and corpus v22 — run 2026-11-19/20

The rule pack of the corrected rules (0.2.0, DECISIONS 2026-11-19) and corpus
v22 built on it (ENGINEERING, v22; `data/compare-v18-v22.md`), on the project
lead's word. **The questions were not loaded**: `rules/questions_fa.yaml` is
reworded and on the server, but the store keeps the questions that were live
until the project lead has proofread the new Persian. Run from the worktree of
the merged commit, with the host files copied there (as §12). No migration.

| step | command | what it did |
|---|---|---|
| 0 | `pg_dump` on the server | `data/backups/db-before-v22-20261119.dump` |
| 1 | `deploy/server.sh deploy` | api and web rebuilt and recreated, healthy; they read v17 meanwhile |
| 2 | `deploy/server.sh data` | `deploy/server.env.example` names v22's three figures and `behnevis-v22.json`. **Before `release`, not after**: `release` refuses a version whose figures are not on the server, and it points the api at `behnevis-v22.json` |
| 3 | `deploy/server.sh corpus-mac v22` | 133,142 / 411,712 / 3,875,620 documents on both sides; no alias moved. The first attempt stopped at its second SSH connection, refused by the server for a few minutes after a burst of connections; the retry reused one connection (`ControlMaster` in the local `deploy/ssh_config`) and ran clean, 4 min 42 s |
| 4 | `deploy/server.sh release v22 lexicon-20261111` | aliases and server `.env`, api recreated. **The rollback is `release v17 lexicon-20261111`**; v17's indices and figures stay on the server |
| 5 | `tools/sync_rules.py` in the api container | `--check`, then for real: rule pack 0.2.0, 250 rules, 17 glide rules |
| 6 | `deploy/server.sh check` | all checks passed, corpus v22, `generate پر` 8,251 forms, the site answers 401 logged out |
| 7 | inside the api container | `/rules`: pack 0.2.0; N-115 *-gun* at row 78 of the new document. `/generate گل`: *golgun* گلگون by N-115, attested at reading level (1,428). `/generate سریدن`: *saru* and *soru* (سرو) are headword homographs — 13,181 occurrences shown, read as *Sarv* or *Sorv*, corpus mark none |

The pages were not viewed logged in on the server.

## 14. The deploy of the questions screen with two boxes — run 2026-11-20

The questions screen shows two boxes, the unanswered and the answered, instead
of six; withdrawn and deferred questions get no box and no count, and a direct
link still opens one (commit `1e2593e`). Code only, on the project lead's word
the same day; the rollback is `deploy` from `73c3db3`. Run from the worktree of
the merged commit, with the host files copied there (as §12).

| step | command | what it did |
|---|---|---|
| 1 | `deploy/server.sh deploy` | api and web rebuilt and recreated, both healthy |
| 2 | `deploy/server.sh check` | all checks passed, corpus v22, the site answers 401 logged out |
| 3 | the web container | the served bundle no longer carries «همهٔ پرسش‌ها»; it carries «پاسخ داده شده» |

The page itself was not viewed logged in on the server.

## 15. Loading the reworded questions — run 2026-11-20

The project lead proofread the Persian of `rules/questions_fa.yaml` (the
2026-11-19 rework, §13) and asked for it to be loaded. The proofreading text
was exported before the last change to L26, which only puts a figure on how
far the word count rises (about two and a half times instead of "much less");
the rest is the text that was read.

| step | command | what it did |
|---|---|---|
| 1 | `deploy/server.sh questions` | dry run: 5 added (L43–L47), 3 reworded (L3, L26, L28), 7 unchanged, 2 withdrawn (L17c, L24) |
| 2 | `deploy/server.sh questions --apply` | the same, written; a second dry run shows 15 unchanged and nothing to do |
| 3 | `/questions` inside the api container | 15 unanswered (14 blocking work, L36 not), 1 answered (L16), 16 withdrawn; the screen's two boxes show 15 and 1 |

The page itself was not viewed logged in on the server.

## 16. Adding the menu-name question (L21) — run 2026-11-20

On the project lead's word, after proofreading the Persian. Run from `main` at
the commit that added L21 to `rules/questions_fa.yaml` (DECISIONS 2026-11-20).
No migration, no data.

| step | command | what it did |
|---|---|---|
| 1 | `deploy/server.sh deploy` | api and web rebuilt with the new questions file, healthy |
| 2 | `deploy/server.sh questions` | dry run: L21 added (4 options), 15 unchanged |
| 3 | `deploy/server.sh questions --apply` | the same, written; a second dry run shows 16 unchanged |
| 4 | `deploy/server.sh check` | all checks passed; the site answers 401 logged out |

The page itself was not viewed logged in on the server.

## 17. The menu renamed after the linguist's ruling on L21 — run 2026-11-21

On the project lead's word. Run from `main` at the rename commit (DECISIONS
2026-11-21). No migration, no data, no questions load.

| step | command | what it did |
|---|---|---|
| 1 | `deploy/server.sh deploy` | api and web rebuilt, healthy |
| 2 | `deploy/server.sh check` | all checks passed; the site answers 401 logged out |
| 3 | grep in the web container's served files | ساختن، چسباندن and شکافتن present; the old `label:"ترکیب"` gone |

The page itself was not viewed logged in on the server.

## 18. The search and build screens in plain Persian — run 2026-11-21

The thirteen interface changes the project lead approved on 2026-11-20
(DECISIONS 2026-11-20), and the new route `GET /corpus/centuries`, on the
project lead's word. Run from the worktree of `57069a6` with the host files
copied there (as §12); a dry run of the copy showed only this change's files
differing, and `uv.lock`, which no image reads. No migration, no data. The
rollback is `deploy` from `d57e2bc`.

| step | command | what it did |
|---|---|---|
| 1 | `deploy/server.sh deploy` | api and web rebuilt and recreated, both healthy (1 min 15 s) |
| 2 | `deploy/server.sh check` | all checks passed, corpus v22; the site answers 401 logged out |
| 3 | inside the api container | `/corpus/centuries` answers `{"first": 11, "last": 20}`; `/rules` serves `traditional_fa` beside each class |
| 4 | grep in the web container's served files | «با این تمام شود» present; «می‌نویسد:» gone |

The page itself was not viewed logged in on the server.

## 19. The score, the table, the plain-Persian texts and the short vowels — run 2026-11-21

The build screen's score from 0 to 100 in a table that sorts and filters
(direction A), the rewritten interface texts across the screens, and the short
vowels on Persian words (DECISIONS 2026-11-21), on the project lead's word to
finish and deploy overnight. Run from `main` at `37f8634`. No migration, no
data: the score reads the productivity figures already on the server. The
rollback is `deploy` from `4af4cfa`, and the questions as they were are in the
backup of step 0.

| step | command | what it did |
|---|---|---|
| 0 | `pg_dump` on the server | `data/backups/db-before-score-20261121.dump`, 13 tables, read back with `pg_restore -l` |
| 1 | `deploy/server.sh deploy` | api and web rebuilt and recreated, both healthy (1 min 9 s) |
| 2 | `deploy/server.sh questions` | dry run: L48 added (5 options), L36 reworded (5 options), 14 unchanged, L21 kept (answered) |
| 3 | `deploy/server.sh questions --apply` | the same, written; a second dry run shows 16 unchanged and nothing to do |
| 4 | `deploy/server.sh check` | all checks passed, corpus v22; the site answers 401 logged out |
| 5 | inside the api container | `/generate رفتن` at two steps: 594 forms, each with `score` and `form_fa_marked` and no `level`; رَفت 100 (70 + 30); 9 at 70 or more, 17 from 40 to 69, 568 below 40 |
| 6 | the web container's served files | «بچسبان» and «شکافتن واژه» present; «تنها به این حروف» gone |
| 7 | the pages, through an SSH tunnel to the web container | the build table for رفتن at 1280 and 390 px wide, one row's evidence open: score, parts out of 70 and 30, marked words, no row cut off |

**The pages were viewed on the server this time**, through the web container
directly (the site password was not used). Not viewed: the compound screen
and the word bank with their marks, and the other screens' new texts beyond
the served-file check.

## 20. Two values in place of one score, the new-words view, and the short vowels everywhere — run 2026-11-21

The build screen's two values (how well built, 0–100, and what the corpus
says), the «واژه‌های تازه» view, and the short vowels on the search, word and
reading screens (DECISIONS 2026-11-21, second), on the project lead's word
(«Yes, deploy»). Run from `main` at `843bd94`. No migration, no data. The
rollback is `deploy` from `d3cb586`, with L36's wording as it was in the
backup of step 0.

| step | command | what it did |
|---|---|---|
| 0 | `pg_dump` on the server | `data/backups/db-before-two-values-20261121.dump`, 13 tables, read back with `pg_restore -l` |
| 1 | `deploy/server.sh deploy` | api and web rebuilt and recreated, both healthy |
| 2 | `deploy/server.sh questions` | dry run: L36 reworded (5 options), 15 unchanged, L21 kept (answered) |
| 3 | `deploy/server.sh questions --apply` | the same, written; a second dry run shows 16 unchanged |
| 4 | `deploy/server.sh check` | all checks passed, corpus v22; the site answers 401 logged out |
| 5 | inside the api container | `/generate رفتن` at two steps: 594 forms, each `score` with `build`, `corpus`, `texts` and no `value`; 12 under their reading, 529 not in the corpus, 59 built 70 or better |
| 6 | the pages, through an SSH tunnel to the web container | at 1280 and 390 px: the build table, the «واژه‌های تازه» view (529 words, رَوِگی and the like at the top), the search for رفتار and its word page headed رَفتار |

The pages were viewed on the server through the web container directly; the
site password was not used.

## 21. The compound page opens on the best-evidenced entry, one entry at a time — run 2026-11-21

The compound page for a spelling with several dictionary entries (دل: the
heart, a tree, an ailment, an adjective) opens on the entry with the most
confirmed words and shows one entry at a time with a switch; a second reading
that is another entry's own is no longer built under the borrower (DECISIONS
2026-11-21, *the compound page*). On the project lead's word («Yes, deploy
now»). Run from the worktree of `c61d77f` (on `bb91a0f`) with the host files
copied there (as §12) and the main checkout's untracked `uv.lock`, so nothing
else on the server changed. **A dry run of the copy by content came first**,
because the server had been running the score rework before it was
committed: from the branch's first base (`d3cb586`) it would have taken that
rework off the site. After the rebase, the dry run showed only this change's
twelve files differing. No migration, no data. The rollback is `deploy` from
`bb91a0f`.

| step | command | what it did |
|---|---|---|
| 1 | `rsync -azcn --itemize-changes …` (the `deploy` copy, dry, by content) | 12 files: the compound route, `compounding.py`, the compound screen, their tests, five docs |
| 2 | `deploy/server.sh deploy` | api and web rebuilt and recreated, both healthy (1 min 17 s) |
| 3 | `deploy/server.sh check` | all checks passed, corpus v22; the site answers 401 logged out |
| 4 | inside the api container | `/compound دل`: Del (24 confirmed), Dal, Dol, dall (0 each), 4,685 built each, not 9,370; جنگ opens on Jang; `Dal` asked by its Latin builds 4,685 |
| 5 | the page, through an SSH tunnel to the web container | at 375 and 1280 px: «دل Del» with the switch and the sentence above it, دِلبَر *delbar* the first row |

The page was viewed on the server through the web container directly; the
site password was not used.

## 22. The poem's metre on the reading screen — run 2026-11-21

The metre step (DECISIONS 2026-11-21, the project lead's «Einbauen,
abschaltbar»), from the worktree of the branch `claude/behnevis-metre-558f23`
rebased on `main` at `2789777`, which was what the server ran. No migration.
**The rollback is `deploy` from `2789777`; turning the step off is
`MURFULU_BEHNEVIS_METRE=off` in the server `.env` and the api recreated**
(`… up -d api`), or removing `data/behnevis-metre-v22.json`.

**A deploy from a worktree needs the gitignored files `deploy` would
otherwise delete on the server.** The dry run (`rsync -n -c --itemize-changes`
with `deploy`'s own options) listed `deploy/cloudflared/config.yml` and
`uv.lock` for deletion until both were copied from the main checkout beside
`deploy/host.env` and `deploy/ssh_config`; after that it listed only this
change's files, nothing to delete, and nothing of the other sessions' work.

| step | command | what it did |
|---|---|---|
| 0 | the dry run above; `md5sum` on the server | only this change's files differ; `behnevis-v22.json` and the lexicon are byte for byte the ones measured |
| 1 | `rsync` of `data/behnevis-metre-v22.json` alone | the labels (3.2 MB, 115,443 poems), checksum the same on both sides. Not `data`: this worktree's `data/` does not hold every file `data` sends; `data` sends the labels from now on |
| 2 | `deploy/server.sh deploy` | api and web rebuilt, api recreated, both healthy (57 s) |
| 3 | `deploy/server.sh check` | all checks passed, corpus v22; the site answers 401 logged out |
| 4 | `/texts` inside the api container | Hafez's ghazal 3, metre هزج مثمن سالم: 91 sure, 22 mid, 46 unsure before; **100 sure, 16 mid, 43 unsure** after. Khayyam's رباعی 1: 20 / 1 / 9 before, 18 / 1 / 11 after |
| 5 | the same, timed | ghazal 3 248 ms a request; a 200-couplet window of the Shahnameh 1.8–2.4 s. Annotating alone, without and with the metre: 29 → 118 ms and 355 → 1,521 ms. The first request after the restart took 10 s, loading the model and the labels |

**Long verse texts are slower**: about 1.2 s more for a 200-couplet window,
and a رباعی's twelve patterns cost the most per line. The page was not viewed
in a browser on the server; the levels were read from `/texts`.

## 23. The compound page as the build table, with a build value of its own — run 2026-11-21

The compound page's list as the build screen's table, with «ساخت» measured
for compounds per second half on its own scale (DECISIONS 2026-11-21,
fourth), on the project lead's word («Ja, beides»: the metre first, then this
on top). Run from the worktree of `0afc3c7`, the branch rebased on `main` at
`b8a0453`, which held the metre the server ran. No migration. **The rollback
is `deploy` from `b8a0453`, then removing the `MURFULU_COMPOUND_HEADS_PATH`
line from the server `.env`** (the `.env` before this deploy is
`~/murfulu/.env.bak-compound-heads-20261121`); without the line the «ساخت»
column says «—» and nothing else changes.

| step | command | what it did |
|---|---|---|
| 0 | the dry run (`rsync -n -c --itemize-changes`, `deploy`'s options) | only this change's files differ, plus `DEPLOY.md` and `OPEN_QUESTIONS.md`, which the server held at the older 6cd429c and b940a30; **no file of the metre**; nothing else deleted |
| 1 | `rsync` of `data/compound_heads-v22.json` alone | 92 KB, checksum the same on both sides. Not `data`: this worktree's `data/` does not hold every file `data` sends |
| 2 | one line in the server `.env`, after a backup | `MURFULU_COMPOUND_HEADS_PATH=/data/compound_heads-v22.json`; `diff` shows that line and nothing else. `MURFULU_BEHNEVIS_METRE` stays unset, so the metre stays on (§22) |
| 3 | `deploy/server.sh deploy` | api and web rebuilt and recreated, both healthy (1 min 8 s) |
| 4 | `deploy/server.sh check` | all checks passed, corpus v22; the site answers 401 logged out |
| 5 | inside the api container | the figures path is set and the metre switch empty; `/compound دل`: *Del* first, دلدار 100 under its reading, دلگیر 84, دلدان 84 not in the corpus; Hafez's ghazal 3 on `/texts`: metre هزج مثمن سالم, 101 sure, 15 mid, 43 unsure (§22 counted 100 / 16 / 43 with the metre, 91 / 22 / 46 without) |
| 6 | the page, through an SSH tunnel to the web container | at 375 and 1280 px: the switch, the build table opening on دلدار 100, the class beside each row on the phone |

The page was viewed on the server through the web container directly; the
site password was not used.

## 24. The most frequent unsure words, and a reading decided once for every like place — run 2026-11-21

The list of unsure spellings and deciding once for every like place
(DECISIONS 2026-11-21, *fifth*), on the project lead's word («Ja,
ausliefern»), from the worktree of `b5a0c30`, the branch on `main` at
`4ed03cd`, which was what the server ran. No migration, no `.env` change.
**The rollback is `deploy` from `4ed03cd`**; the list file can stay (nothing
reads it without this code), or be removed.

| step | command | what it did |
|---|---|---|
| 0 | the dry run (`rsync -n -c --itemize-changes`, `deploy`'s options); `md5sum` on the server | only this change's files differ, plus `DEPLOY.md`, older on the server; nothing deleted. Every file this change touches is on the server exactly as in `4ed03cd`, so the metre (§22) and the compound table (§23) are not rolled back; `behnevis-v22.json` and the metre labels are byte for byte the ones measured; `MURFULU_BEHNEVIS_METRE` is not in the `.env`, so the metre stays on |
| 1 | `/texts` inside the api container, before | Hafez's ghazal 3: metre هزج مثمن سالم, 100 sure, 16 mid, 43 unsure; `/texts/unsure` 404 |
| 2 | `rsync` of `data/behnevis-unsure-v22.json` alone | 5.8 MB, 2,000 spellings, checksum the same on both sides |
| 3 | `deploy/server.sh deploy` | api and web rebuilt and recreated, both healthy (1 min 9 s) |
| 4 | `deploy/server.sh check` | all checks passed, corpus v22; the site answers 401 logged out |
| 5 | inside the api container, after | ghazal 3 unchanged (the same metre, 100 / 16 / 43); `/texts/unsure` serves 2,000 spellings, است first (220,461 unsure places); `/texts/unsure/بود` lists 143,938, no decisions; `/compound دل` still carries its build values (100, 100, 84, 84) |
| 6 | the pages, through an SSH tunnel to the web container, headless Chromium at 375 and 1280 px | the list's fifty rows; a spelling opened shows its three reaches (everywhere, after, before one word) inside the screen; ghazal 3 shows 100 / 16 / 43 levels; an unsure word's panel (شیرازی) offers «فقط همین‌جا», «هر جا پس از «ترک»», «هر جا پیش از «به»» and «هر جا که «شیرازی» آمده (۱۳۴ جا)»; nothing scrolls sideways. Nothing was saved |

The site password was not used. No decision exists yet on the server: the
model reads decisions at its next build (`deploy/server.sh proposals`, then
`tools/build_behnevis.py`, then `data`).

## 25. The automatic suggestions beside the most frequent unsure words — run 2026-11-22

**Run 2026-11-22 on the project lead's word («Yes, deploy»), from the
worktree of the branch `unsure-suggestions`.** What it did: the dry run listed
only this change's files and nothing to delete; the server's list had the md5
below; before, `/texts/unsure?size=1` had no `suggestions` key; the
suggestions file went alone (md5 `906f198f183f3a63e953b91bc42b6b91` on both
sides); `deploy` rebuilt and recreated api and web, both healthy (60 s);
`check` passed (corpus v22, 401 logged out); after, `/texts/unsure?size=2`
served 2,000 suggestions (است *ast*, right_share 0.881), بود *bud* matching
*Bud* and شود *šavad*, no decision anywhere; the list page through an SSH
tunnel at 375 px showed the rows and شود's box, nothing scrolling sideways.
Not checked on the server: ghazal 3's counts and the word panel (checked on the
local run before). The table below is the plan as it was written. The change is the branch
`unsure-suggestions` on `main` at `6d7f2d1`, which is what the server runs
(§24): a reading made offline for each listed spelling, shown beside the list
and in the word panel, never applied (DECISIONS 2026-11-22). No migration, no
`.env` change: `MURFULU_BEHNEVIS_SUGGEST` stays unset, so the suggestions show
wherever their file is.

**One data file goes with it**: `data/behnevis-suggest-v22.json` (about
450 KB), gitignored and never committed — its rows quote corpus words. It is
written on the Mac by `tools/import_reading_suggestions.py` (ENGINEERING) and
was checked against `data/behnevis-unsure-v22.json` with md5
`cb9fda79a8db9fe0b913c5bf2e4a6089`; the server's list must be that file, or
the rows' examples and ranks may not be the ones served.

| step | command | what it should show |
|---|---|---|
| 0 | from the branch's worktree, with the host files and the main checkout's untracked `uv.lock` copied beside it (as §22); the dry run (`rsync -n -c --itemize-changes`, `deploy`'s options); `md5sum` on the server | only this change's files differ (the suggestion code, the split panels, `deploy/server.sh`, both compose files, the docs); nothing deleted; `behnevis-unsure-v22.json` has the md5 above |
| 1 | inside the api container, before | `/texts/unsure?size=1` has no `suggestions` key; Hafez's ghazal 3 on `/texts`: 100 sure, 16 mid, 43 unsure (§24) |
| 2 | `rsync` of `data/behnevis-suggest-v22.json` alone | checksum the same on both sides. Not `data`: a worktree's `data/` does not hold every file `data` sends (from this change on, `data` sends the suggestions with the list) |
| 3 | `deploy/server.sh deploy` | api and web rebuilt and recreated, both healthy |
| 4 | `deploy/server.sh check` | all checks pass, corpus v22; the site answers 401 logged out |
| 5 | inside the api container, after | `/texts/unsure?size=2`: `suggestions.spellings` 2,000; است *ast*, right_share 0.881; `/texts/unsure/بود`: the suggestion *bud* matches *Bud*; no decision anywhere; ghazal 3 still 100 / 16 / 43 |
| 6 | the pages, through an SSH tunnel to the web container, at 375 and 1280 px | a row shows «پیشنهاد خودکار: …»; شود's panel shows the box with *šavad*; ghazal 3's آرد shows it «برای سطر دیگری»; nothing scrolls sideways; nothing is saved |

**The rollback.** Hiding the suggestions needs no deploy: remove
`data/behnevis-suggest-v22.json` on the server (the api reads its absence at
the next request), or set `MURFULU_BEHNEVIS_SUGGEST=off` in the server `.env`
after a backup and recreate the api (`… up -d api`; both compose files pass
the variable to the api from this change on). Taking the code back is
`deploy` from `6d7f2d1`; the file can stay, nothing else reads it. No
decision is made by the suggestions, so nothing in the database needs undoing.

## 26. A star on a reading the bank lacks, and the list for karbon with the linguist's confirmation — run 2026-11-22

The star and the list (DECISIONS 2026-11-22, *second*), on the project lead's
word («آره منتشر کن»), from the worktree of the branch `karbon-official` at
`e281c42`, two commits on `main` at `fca9862`, which was what the server ran
(§25). No migration, no `.env` change, no data file. **The rollback is
`deploy` from `fca9862`**; a confirmation saved meanwhile stays in the
feedback store, where nothing else reads it.

| step | command | what it did |
|---|---|---|
| 0 | from the branch's worktree, with the host files and the main checkout's untracked `uv.lock` copied beside it; the dry run (`rsync -n -c --itemize-changes`, `deploy`'s options) | 25 files differ: this change's 24 and `DEPLOY.md`, older on the server; nothing deleted |
| 1 | inside the api container, before | Hafez's ghazal 3 on `/texts`: 100 sure, 16 mid, 43 unsure, no word says what the bank holds; `/texts/karbon` 404; `/texts/unsure` 2,000 spellings with their suggestions (§25) |
| 2 | `deploy/server.sh deploy` | api and web rebuilt and recreated, both healthy (1 min 6 s) |
| 3 | `deploy/server.sh check` | all checks passed, corpus v22, `lexicon-20261111`; the site answers 401 logged out |
| 4 | inside the api container, after | ghazal 3 unchanged (100 / 16 / 43); each of its 159 words says what the bank holds, and 75 readings are not the bank's; `/texts/karbon` serves 11 rows, the function-word readings the bank lacks (5 with no reading for the spelling, 6 with another), none confirmed; `/texts/unsure` as before |
| 5 | the pages, through an SSH tunnel to the web container, at 375 px and at the desktop width | ghazal 3 shows the stars (*\*Širāzi*, *\*rā*, *\*xāl*, *\*o*) and the legend's sentence; the list shows its two groups, eleven rows and eleven buttons; the opener links to the list; nothing scrolls sideways. Nothing was saved |
| 6 | the public address, logged out | 401 on `/` and on `/texts?view=karbon` |

The site password was not used. No confirmation exists yet on the server.
Not checked on the server: a word's panel, and giving or taking back a
confirmation (both checked on the local run before, against a throwaway
store). The star's count differs from the local run's 74 because the server
reads with the v22 model.

## 27. A spelling's count in plain words, and the corpus lines under «شواهد» on both tables — run 2026-11-22

The clearer corpus cell and the lines (DECISIONS 2026-11-22, *third*), on the
project lead's word («آره، منتشر کن»), from the main checkout at `64626be`,
one commit on `d264fc5` — §26's record, docs only, on `e281c42`, which was
what the server ran. The interface only: no migration, no `.env` change, no
data file. **The rollback is `deploy` from `d264fc5`**; nothing is saved by
the change, so nothing in the database needs undoing.

| step | command | what it did |
|---|---|---|
| 0 | the dry run (`rsync -n -c --itemize-changes`, `deploy`'s options) | 19 files differ: this change's 16, and `DEPLOY.md`, `FOR_THE_LINGUIST.md` and `OPEN_QUESTIONS.md`, older on the server; nothing deleted |
| 1 | `deploy/server.sh deploy` | api and web rebuilt and recreated, both healthy (33 s) |
| 2 | `deploy/server.sh check` | all checks passed, corpus v22, `lexicon-20261111`; the site answers 401 logged out |
| 3 | the served script, through an SSH tunnel to the web container | holds «شاید واژه‌ای دیگر با همین املا» and no longer «همین حروف در» |
| 4 | the pages, through the same tunnel, at 375 px | the compound page for دل opens on دلدار (ساخت 100), and its «شواهد» lists three texts under the sentences, the word marked, each line with «در متن ←»; the build page for رفتن shows رو with «۱۰٬۵۴۷ متن · شاید واژه‌ای دیگر با همین املا», and its «شواهد» opens with «پیکره» open and three texts under the figures; nothing scrolls sideways. Nothing was saved |
| 5 | the public address, logged out | 401 on `/` and on `/compound` |

The site password was not used. Not looked at on the server: the whole list
behind «نشان دادن همهٔ شواهد», the chip's ⓘ, and the desktop width (all
three on the local run before). The compound page's first answer after the
restart took more than fifteen seconds; the next took 1.3 s (`limit=0`).

**Two browser tests fail against the Mac's stack, with this change and
without it** (run on an untouched copy of `d264fc5` to be sure): the compound
table's «ساخت» value (`layout.spec.ts`; the Mac's api has no
`MURFULU_COMPOUND_HEADS_PATH`, so every compound's score is null there) and
the reading screen's panel for a word with several readings
(`texts.spec.ts`; cause not looked into). Each fails at both widths, so
four runs; the rest of the suite passed or skipped.

## 28. The reading screen's legend without its three opening sentences — run 2026-11-22

The removal (DECISIONS 2026-11-22, *fourth*), on the project lead's word
(«آره، منتشر کن», a second time the same day), from the main checkout at
`a27e14b`, one commit on `ee3735c`, which was what the server ran (§27). One
source file, `web/src/screens/texts/Reader.tsx`; no migration, no `.env`
change, no data file. **The rollback is `deploy` from `ee3735c`.**

| step | command | what it did |
|---|---|---|
| 0 | the dry run (`rsync -n -c --itemize-changes`, `deploy`'s options) | 4 files differ: `Reader.tsx`, and `DECISIONS.md`, `DEPLOY.md` and `FRONTEND.md`; nothing deleted |
| 1 | `deploy/server.sh deploy` | api and web rebuilt and recreated, both healthy (37 s) |
| 2 | `deploy/server.sh check` | all checks passed, corpus v22, `lexicon-20261111`; the site answers 401 logged out |
| 3 | the served script, through an SSH tunnel to the web container | no longer holds «زیر هر واژه، خوانشی آمده»; still holds the legend's marks and §27's «شاید واژه‌ای دیگر با همین املا» |
| 4 | Hafez's ghazal 3 on the reading screen, through the same tunnel, at 375 px | the legend opens on its four marks, then the star's sentence; the paragraph is gone; the words stand under it with their readings as before (160 buttons); nothing scrolls sideways. Nothing was saved |
| 5 | the public address, logged out | 401 on `/` and on `/texts` |

The site password was not used. Not looked at on the server: the desktop
width, a word's panel, and a text without the automatic reading (whose
legend this change does not touch). The reading screen's first answer after
the restart took more than six seconds.

## 29. The mark before a diphthong follows the reading, and L48 reworded — run 2026-11-22

The marks (DECISIONS 2026-11-22, *fifth*), on the project lead's word («Yes,
publish»), from the main checkout at `d29b57a`, one commit on `97bc26c`,
which was what the server ran (§28). One source file,
`src/murfulu/behnevis/vowels.py`, and the wording of one open question; no
migration, no `.env` change, no data file. **The rollback is `deploy` from
`97bc26c`, then `questions --apply` from there** to put L48's old sentence
back; nothing else is stored.

| step | command | what it did |
|---|---|---|
| 0 | the dry run (`rsync -n -c --itemize-changes`, `deploy`'s options) | 8 files differ: this change's 7 and `DEPLOY.md`; nothing deleted |
| 1 | inside the api container, before | `vocalise`: *vey* وَی, *vay* وَی, *now* نَو, *peyvand* پَیوَند |
| 2 | `deploy/server.sh deploy` | api rebuilt and recreated, healthy (53 s); web rebuilt, its container left as it was |
| 3 | `deploy/server.sh check` | all checks passed, corpus v22, `lexicon-20261111`; the site answers 401 logged out |
| 4 | inside the api container, after | *vey* وِی, *vay* وَی, *now* نُو, *peyvand* پِیوَند |
| 5 | `deploy/server.sh questions`, then `--apply`, then again | dry run: 1 reworded (L48), 15 unchanged, 1 kept (L21, answered); applied; the second dry run: 16 unchanged, nothing to do. `/questions` serves L48 open, unanswered, with the new sentence |
| 6 | the reading screen through an SSH tunnel to the web container, at 375 px (میبدی, کشف الاسرار, the first text) | all 46 وی read *vey* stand as وِی; مِی *Mey*, پِیوَستَم, نُو *now* beside them; nothing scrolls sideways. Nothing was saved |
| 7 | the public address, logged out | 401 on `/` and on `/texts` |

The site password was not used. Not looked at on the server: the build
table, the compound table, the word bank and the search results, which take
their marks from the same function (step 4), and the questions screen
itself. The reading screen's first answer for that long text after the
restart took 9.6 s.

## 30. The linguist's Behnevis version 1, the written line on the reading screen, and questions L58–L66 — run 2026-12-04

The Behnevis work of 2026-12-03/04 (DECISIONS 2026-12-03 *third* to
2026-12-04): the writing rules of the linguist's version 1, the readings,
the unmarked ezafe in prose, rule 3's ˈ, the written line under each line of
the reading screen, and the nine Behnevis questions in the app. On the
project lead's word (2026-12-04, four actions: push, deploy, load L58–L66,
post the karbon request, UPSTREAM B15). `main` was fast-forwarded from
`fc205fa` to `b41b666` and pushed; run from the worktree of `b41b666` with
the host files, `.denylist` and the main checkout's untracked `uv.lock`
copied beside it. No migration, no `.env` change, no data file: the new code
reads `rules/` (in the image) and the bank's word classes from the lexicon
already served. **The rollback is `deploy` from `d29b57a`**; the questions
are in the backup of step 1 (restoring it also drops any answer given
since, so withdrawing L58–L66 through `rules/questions_fa.yaml` is the
gentler way).

**The server ran `d29b57a` (§29), not `fca9862`.** The dry run listed 13
files besides this change's 92 (README, eight docs, four corpus and
semantic tools); each was byte for byte `d29b57a`'s copy, and `main` changed
all 13 after that deploy, so nothing the site ran was missing from `main`.

| step | command | what it did |
|---|---|---|
| 0 | the dry run (`rsync -n -c --itemize-changes`, `deploy`'s options); `md5sum` on the server | 105 files differ: this change's 92 and the 13 above; nothing deleted. `behnevis-v22.json` (`15a6da99…`) and `lexicon-20261111.sqlite` (`f3f1471c…`) are the files the measure below ran with |
| — | on the Mac, before | `make check`: ruff, mypy, pytest 4,200 passed, 179 skipped; `tools/public_check.py --all` clean; `tools/measure_behnevis_gold.py run`: development half 301/386 (78.0 %), held-out half 284/400 (71.0 %). The web checks: lint (2 warnings) and types clean; Vitest 515 of 516, the one failure a time limit in `build.test.tsx` that fails the same way on `fc205fa` and passes alone (OPEN_QUESTIONS S57) |
| 1 | `pg_dump` on the server | `data/backups/db-before-behnevis-20261204.dump`, 13 tables, read back with `pg_restore -l` |
| 2 | inside the api, before (through an SSH tunnel to the web container) | 34 questions: 14 blocking and unanswered, 2 open, 2 answered, 16 withdrawn. The Golestan's preface (`ganjoor:saadi:41293`): 120 units, 199 lines, none with a written line; readings 1,064 sure, 394 mid, 984 unsure |
| 3 | `deploy/server.sh deploy` | api and web rebuilt and recreated, one restart each, both healthy (1 min 28 s); db, Elasticsearch, Caddy and the tunnel left running |
| 4 | `deploy/server.sh check` | all checks passed, corpus v22, `lexicon-20261111`; the site answers 401 logged out |
| 5 | inside the api, after | the preface: 199 of 199 lines carry the written line (*Az Dast o Zabān ke bar āid*); readings 1,088 sure, 401 mid, 953 unsure. The first request after the restart took 15 s |
| 6 | `deploy/server.sh questions`, then `--apply`, then again | dry run: 9 added (L58–L66, 3 or 4 options each), 16 unchanged, L21 kept (answered), nothing reworded or withdrawn; applied; the second dry run: 25 unchanged, nothing to do. `/questions`: 43, of them 23 blocking and unanswered |
| 7 | the pages through the same tunnel, headless Chromium at 375 px | the questions screen counts 25 unanswered; each of L58–L66 shows its example table (4 to 10 rows) and the page stays 375 px wide; the preface shows the written line under each of its 199 lines, 375 px wide. Nothing was saved |
| 8 | the public address, logged out | 401 on `/`, `/questions`, `/api/questions` and `/texts` |

The site password was not used. Not looked at on the server: the desktop
width, a word's panel with its rule list, and verse (all on the local run of
2026-12-03). The browser layout tests could not be judged on the Mac: its
local stack runs an image older than the server's (no `/corpus/centuries`)
and timed out under the run; 40 tests failed with this change and 55 with
`fc205fa`'s frontend against the same stack, none of the difference caused
by this change (S57).

## 31. One red on the reading screen: the written line boxes what the word row boxes — run 2026-12-04

The change of DECISIONS 2026-12-04 (*third*), on the project lead's word
(«بله، درست کن») the same day: a form in the written line carries the red
dashed box wherever the word row boxes a word it holds, as well as where a
writing rule is left open on it, and each written part names all its words
(`words`). Run from the worktree of `main` at `928b13b`, one commit on
`9aeaca3` (§30's record, docs only, on `b41b666`, which was what the server
ran). No migration, no `.env` change, no data file. **The rollback is
`deploy` from `b41b666`.**

| step | command | what it did |
|---|---|---|
| — | on the Mac, before | `make check`: ruff, mypy, pytest 4,201 passed, 179 skipped; `tools/public_check.py --all` clean; the gold measure unchanged (78.0 % and 71.0 %); Vitest 517 of 518, the one failure the time limit of OPEN_QUESTIONS S57 |
| 0 | the dry run (`rsync -n -c --itemize-changes`, `deploy`'s options) | 13 files differ: this change's 9 and four docs of §30's record, older on the server; nothing deleted |
| 1 | `deploy/server.sh deploy` | api and web rebuilt and recreated, one restart each, both healthy (1 min 17 s) |
| 2 | `deploy/server.sh check` | all checks passed, corpus v22, `lexicon-20261111`, 43 questions; the site answers 401 logged out |
| 3 | the preface (`ganjoor:saadi:41293`) through an SSH tunnel to the web container, headless Chromium at 375 px | in its second line «منّت» is boxed in both rows, the same red (`rgb(163, 51, 42)`, dashed); the written form's title says «خوانش نامطمئن». On the whole text 953 forms of the written line carry the unsure box and 953 words of the word row are unsure; 135 forms have a rule left open; the page stays 375 px wide. Nothing was saved |
| 4 | the public address, logged out | 401 on `/` and on `/texts` |

The site password was not used.

## 32. The vowel marks around ع follow rule 3's ˈ — run 2026-12-04

The change of DECISIONS 2026-12-04 (*evening*): the short-vowel marks no
longer sit on karbon's stand-in vowel for ع (شعَر), but where the word has
its vowel (شِعر). On the project lead's word («Ja, auf den Server»), relayed
the same day. `main` was fast-forwarded from `cf58548` to `27d5d2b` (the fix
`e372790` and the record of its second review) and pushed; run from the main
checkout, whose untracked `uv.lock` the dry run found identical on the
server. The server ran `928b13b`'s code (§31). No migration, no `.env`
change, no data file. **The rollback is `deploy` from `cf58548`.**

| step | command | what it did |
|---|---|---|
| — | on the Mac, before | `make check` on the merged `main`: ruff, mypy, pytest 4,231 passed, 179 skipped; `tools/public_check.py --all` clean. No file under `web/` changed, so the web checks were not run |
| 0 | the dry run (`rsync -n -c --itemize-changes`, `deploy`'s options) | 9 files differ: this change's 8 and `DEPLOY.md` (§31's record); the rest differ only in time stamp; nothing deleted |
| 1 | inside the api, before | `vocalise`: *šear* شعَر, *maani* معَنی, *lal* لعل, *taan* طعَن, *Ešq* عِشق, *mosāel* مُسائل. Ghazal 161 (`ganjoor:hafez:2290`) through the api: شعَر, معَنی, لعلِ unmarked, طعَنِ |
| 2 | `deploy/server.sh deploy` | api rebuilt and recreated, healthy; the web image came from the cache and its container was left running (1 min 8 s) |
| 3 | `deploy/server.sh check` | all checks passed, corpus v22, `lexicon-20261111`, 43 questions; the site answers 401 logged out |
| 4 | inside the api, after | شِعر, مَعنی, لَعل, طَعن, عِشق, مُسائِل. Ghazal 161, all 110 words: exactly these four changed, to شِعر, مَعنی, لَعلِ, طَعنِ. Ghazal 3 (`ganjoor:hafez:2132`), 159 words: two changed, دعَا → دُعا and سعَادَتمَند → سَعادَتمَند; the other 157 as before. The first request for ghazal 161 after the restart took 13 s |
| 5 | both ghazals through an SSH tunnel to the web container, headless Chromium at 375 px | ghazal 161 opens on «کی شعر تر انگیزد خاطر که حزین باشد»: شِعر in verse 1, مَعنی in its second half, لَعلِ in verse 2, طَعنِ in verse 3; none of شعَر, معَنی, طعَنِ on the page. Ghazal 3 shows its usual words (عِشق, عِصمت, لَعلِ, دُعا). Both pages stay 375 px wide. Every request but a GET was blocked, and none was made. Nothing was saved |
| 6 | the public address, logged out | 401 on `/`, `/texts` and `/api/texts/ganjoor:hafez:2290` |

The site password was not used.

## 33. The linguist's version 4, his answers, and the meaning sentences — run 2026-12-05

The work of DECISIONS and FINDINGS 2026-12-05: his rules version 4 as the
pack (0.3.0, with kārnām counted as nām), his rule numbers on every screen,
the seven questions his own documents settle withdrawn, the meaning
sentences with the screen «معناها» where he decides on them, and a mark on
every Dehkhoda definition the lexicon cut. On the project lead's word
(«آره، ببر روی سرور»), relayed the same day. The branch was renamed to
`claude/rules-v4` and pushed, and `main` was fast-forwarded from `3c51628`
to `042ef11` and pushed; run from the branch's worktree with the main
checkout's local host files and untracked `uv.lock` beside it. The server
ran `3c51628`'s code (§32). Migration 0011; no `.env` change, no data file,
no corpus or search-index change — the index is rebuilt only once he has
accepted sentences (OPEN_QUESTIONS S58). **The rollback is `deploy` from
`3c51628`**, with the backup below if the two new tables must go too
(migration 0011 only adds them; the old code never reads them).

| step | command | what it did |
|---|---|---|
| — | on the Mac, before | ruff, mypy, pytest and the 532 web tests green on `2887f8a`; `042ef11` only adds the `meanings` command to `deploy/server.sh` (`bash -n` clean); `tools/public_check.py --all` clean |
| 0 | the dry run (`rsync -n -c --itemize-changes`, `deploy`'s options) | 101 files differ: the 100 the commits changed and `DEPLOY.md` (§32's record); the rest differ only in time stamp; nothing deleted |
| 1 | `pg_dump` on the server | `data/backups/db-before-rules-v4-20261205.dump`, 791 KB, 13 tables listed by `pg_restore -l`; the store was at migration 0010 |
| 2 | inside the api, before | `/generate` at two steps with `limit=0`, as the build screen asks: خانه 4.1 s and 8.1 MB, دل 22.2 s and 42.2 MB |
| 3 | `deploy/server.sh deploy` | api and web rebuilt and recreated, both healthy (81 s) |
| 4 | `deploy/server.sh migrate` | 0010 → 0011, the two meaning-sentence tables, empty (4 s) |
| 5 | `deploy/server.sh questions`, then `--apply` | L28 reworded (4 options); L25, L26 and L43–L47 withdrawn, each with the document that settles it; L2, L3, L10, L10b, L10c, L17d and L21 kept as answered; 11 unchanged. A second dry run: nothing to do |
| 6 | `deploy/server.sh meanings`, then `--apply` | 215 added. A second dry run: 215 unchanged |
| 7 | `deploy/server.sh check` | all checks passed, corpus v22, `lexicon-20261111`, 43 questions; the site answers 401 logged out |
| 8 | inside the api, after | pack `0.3.0+karnam-as-nam`. خانه 4.2 s (3.2 s warm), 4,174 forms, 8.4 MB; دل 20.3 s (17.6 s warm), 22,238 forms, 43.5 MB; بلند 11.0 s, 9,473 forms; رفتن 2.6 s, 2,136 forms. No form carries a meaning yet: none is accepted |
| 9 | the pages, through an SSH tunnel to the web container, headless Chromium at 1280 and 375 px | the build screen for خانه: «۴٬۱۷۴ واژه», the answer in 3.5 s and the table on screen in 4.6 s, Dehkhoda's definition with «دنبالهٔ این تعریف در دهخدا هست…» under it; دل on screen in 20 s, رفتن in 2.8 s. «معناها»: ۲۱۵ waiting, ۰ accepted, ۰ set aside, rules headed by his numbers (۱ bā-, ۲ bar-). The questions: ۱۲ waiting, ۸ answered, L28 first in its version-4 wording («ردیف‌های ۲۰۸ تا ۲۲۵ نسخهٔ ۲ دسامبر»). No page wider than its window. Every request but a GET was blocked, and none was made; nothing was clicked |
| 10 | the public address, logged out | 401 on `/`, `/meanings`, `/questions` and `/api/meanings` |

**The build screen did not get slower.** Counting kārnām as nām makes the
two-step pool of the *whole lexicon* 13 times larger, but one noun gains
about 4% (دل 21,423 → 22,238 forms with the switch off and on, measured on
the Mac); a verb nearly doubles (رفتن 1,142 → 2,136). دل's 18–22 s were the
same before the deploy: they are the cost of 22,000 forms with their corpus
figures in one 43 MB answer, not of this change.

The site password was not used.

## 34. The questions screen shows only what still waits — run 2026-12-05

DECISIONS 2026-12-05 (*evening*): the linguist sees only the questions in
state `open` or `blocked`; what he answered, and what we withdrew or set
aside, is neither listed, counted nor opened from a link, and the box
«پاسخ داده شده» with its filter is gone. The question he has just answered
stays on screen until he moves on. On the project lead's word («what has
been answered, hide it»), relayed the same day. `main` was fast-forwarded
from `1b2cdcd` to `d07377e` (branch `claude/hide-answered-questions`) and
pushed. Nothing writes to the store, so no backup was taken (§33's of the
same afternoon is the latest). No migration, no `.env`, no data file; the API
is unchanged, and every ruling stays readable for us at
`/api/questions?state=answered` and `/api/questions/{reference}`. **The
rollback is `deploy` from `1b2cdcd`.**

| step | command | what it did |
|---|---|---|
| — | on the Mac, before | ruff, mypy, pytest, `tsc`, oxlint (warnings only, none new) and the web tests: 27 of 27 on the questions screen; in the full run one build-screen test ran out of time and passes alone, 44 of 44 (S57). A Codex review found two faults, both fixed with a test each: Back brought an answered question back, and the bar counted it («۱ از ۲» beside a box saying one). A second Codex review found nothing |
| 0 | the dry run (`rsync -n -c --itemize-changes`, `deploy`'s options) | 8 files differ: the 3 of the questions screen, `DECISIONS.md`, and §33's four doc files; nothing deleted |
| 1 | `deploy/server.sh deploy` | api and web rebuilt and recreated, healthy (43 s) |
| 2 | `deploy/server.sh check` | all checks passed, corpus v22, 43 questions in the store; the site answers 401 logged out |
| 3 | the store, through the API | open L36, L48; blocked L61–L66; answered L2, L3, L10, L10b, L10c, L16, L17d, L21, and since §33 **L28, L58, L59 and L60** (ruled 17:06–17:22); 23 withdrawn |
| 4 | the screen, through an SSH tunnel to the web container, headless Chromium at 1280 and 375 px | the box says ۸ بی‌پاسخ; the pager walks L61, L62, L63, L64, L65, L66, L36, L48, «پرسش ۱ از ۸» to «۸ از ۸»; no box or badge «پاسخ داده شده»; the only buttons are the pager's, «ثبت پاسخ» and «بازخورد». Links to L2, L10, L17d, L16 (answered) and L26, L43 (withdrawn) open on L61 and rewrite the address to it. Neither width wider than its window. Every request but a GET was blocked, and none was made; only the pager was pressed |
| 5 | the public address, logged out | 401 on `/questions`, `/api/questions` and `/api/questions/L2` |

The site password was not used.

## 35. «معناها» shows only the drafts still waiting — run 2026-12-05

DECISIONS 2026-12-05 (*evening, later*): the project lead's «hide what has
been answered» covers the rule-meanings screen too. `/meanings` asks the API
for `state=draft` alone, lists and counts only those, and has no filter boxes
for what he accepted or set aside and no count of his decisions; a sentence
decided on a visit stays where it was until he leaves the screen. Relayed
the same evening; the same word as §34 covers it. `main` was fast-forwarded
from `da60701` to `63c9f8b` and pushed. Nothing writes to the store (no
backup; §33's is the latest), no migration, the API unchanged. **The rollback
is `deploy` from `da60701`.**

| step | command | what it did |
|---|---|---|
| — | on the Mac, before | ruff clean, pytest passed, `tsc` clean, the web tests 532 of 532; a Codex review found nothing, and checked against the API in memory that `state=draft` and `counts.draft` give what the screen assumes |
| 0 | the dry run (`rsync -n -c --itemize-changes`, `deploy`'s options) | 6 files differ: the 3 of the screen, `DECISIONS.md`, and §34's `DEPLOY.md` and `OPEN_QUESTIONS.md`; nothing deleted |
| 1 | `deploy/server.sh deploy` | api and web rebuilt and recreated, healthy (41 s) |
| 2 | `deploy/server.sh check` | all checks passed; the site answers 401 logged out |
| 3 | the store, through the API | 215 drafts, none accepted, corrected or set aside yet — so the hiding is shown by the tests, not yet by a real decision |
| 4 | both screens, through an SSH tunnel to the web container, headless Chromium at 1280 and 375 px | «معناها» asked only `/api/meanings?state=draft`; the box says ۲۱۵ در انتظار تصمیم; 215 cards, all drafts; no box or button «پذیرفته» or «کنار گذاشته», no «تصمیم گرفته‌اید». The questions screen as in §34: ۸ بی‌پاسخ, «پرسش ۱ از ۸». No page wider than its window. Every request but a GET was blocked, and none was made; nothing was clicked |
| 5 | the public address, logged out | 401 on `/meanings` and `/api/meanings` |

The site password was not used.

## 36. §35 reverted: «معناها» shows every sentence again — run 2026-12-05

The request behind §35 was misread («tu bakhshe manaye dasturha» began a
question about rule numbers); the project lead then said nothing should be
hidden on the meanings screen. The three files of the screen were reverted to
their state at `da60701` (the version live since §33) and the decision marked
withdrawn (DECISIONS 2026-12-05, *evening, later*). The questions screen of
§34 stays. `main` was fast-forwarded from `63f93e9` to `0431649` and pushed.
No store change, no migration.

| step | command | what it did |
|---|---|---|
| — | on the Mac, before | the screen's three files identical to `da60701` (`git diff` empty); the meanings and questions tests 32 of 32; `tsc` clean |
| 0 | the dry run | 5 files differ: the screen's 3, `DECISIONS.md`, `DEPLOY.md` (§35); nothing deleted |
| 1 | `deploy/server.sh deploy` | api and web rebuilt and recreated, healthy (17 s) |
| 2 | `deploy/server.sh check` | all checks passed; the site answers 401 logged out |
| 3 | both screens, through an SSH tunnel to the web container, headless Chromium at 1280 and 375 px | «معناها» asks `/api/meanings` (every state but withdrawn) again; the three boxes ۲۱۵ در انتظار تصمیم, ۰ پذیرفته, ۰ کنار گذاشته; «از ۲۱۵ جمله، دربارهٔ ۰ جمله تصمیم گرفته‌اید»; 215 cards. The questions screen unchanged: ۸ بی‌پاسخ, «پرسش ۱ از ۸». No page wider than its window. Every request but a GET was blocked, and none was made; nothing was clicked |

The site password was not used.

## 37. His four answers of the evening: rule 226, and his examples corrected — run 2026-12-05

The work of DECISIONS and FINDINGS 2026-12-05 (night): L28 as his rule 226,
nām + nām (N-145, pack 0.3.1), and L58–L60, which needed no change to the
system and correct his Behnevis examples instead. On the project lead's word
(«آره، پیاده کن و ببر»), relayed the same day, for these four answers
exactly. Committed as `4faac04` on `claude/rule-226-and-behnevis-capitals`,
pushed, and `main` fast-forwarded from `0ebfbdc` and pushed; run from the
branch's worktree with the main checkout's host files and untracked
`uv.lock` beside it, each checked identical. The server ran `0431649`'s code
(§36). No migration, no `.env` change, no data file, no corpus or
search-index change. **The rollback is `deploy` from `0ebfbdc`**; the one
new meaning sentence (N-145) would then stand for a rule the pack does not
have, and is removed with the backup below or left as an unused draft.

| step | command | what it did |
|---|---|---|
| — | on the Mac, before | ruff, mypy (206 files) and the whole pytest suite green; `tools/public_check.py --all` clean; an independent Codex review found three things (a later document carrying rule 226 could not continue N-145; six nouns of his examples still small; the measurement called near matches exact), all fixed, and a second review of the fixes found nothing |
| — | inside the api, before (measured earlier the same evening) | `/generate` at two steps with `limit=0`: خانه 4.8 s, 8.4 MB, 4,174 forms; دل 22.1 s, 43.5 MB, 22,238 forms; pack `0.3.0+karnam-as-nam` |
| 0 | the dry run (`rsync -n -c --itemize-changes`, `deploy`'s options) | 36 files differ: the 35 the commit changed and `DEPLOY.md` (§36's record); nothing deleted |
| 1 | `pg_dump` on the server | `data/backups/db-before-rule-226-20261205.dump`, 804 KB, 15 tables listed by `pg_restore -l`; the store at migration 0011, 215 meaning sentences, all drafts; L28, L58, L59, L60 answered |
| 2 | `deploy/server.sh deploy` | the api rebuilt and recreated, healthy; the web image unchanged (71 s) |
| 3 | `deploy/server.sh questions` | nothing to do: 8 unchanged, 11 kept as answered (L58–L60 among them, «has a ruling; its wording is left alone»), 0 added or withdrawn. Not applied |
| 4 | `deploy/server.sh meanings`, then `--apply` | N-145 added. A second dry run: 216 unchanged |
| 5 | `deploy/server.sh check` | all checks passed, corpus v22, `lexicon-20261111`, 43 questions; the site answers 401 logged out |
| 6 | inside the api, after | pack `0.3.1+karnam-as-nam`. خانه 4.1 s (3.0 s warm), 8.4 MB; دل 20.7 s (18.7 s warm), 43.5 MB — the same answers as before. `/compound` with `partner`: روز + نامه → Ruznāme / روزنامه by N-145 (4.0 s); خانه + باغ and شاه + راه in 0.05 s; مرد alone: no N-145 row |
| 7 | the pages, through an SSH tunnel to the web container, headless Chromium at 1280 and 375 px | «معناها»: 216 cards, «از ۲۱۶ جمله، دربارهٔ ۰ جمله تصمیم گرفته‌اید», rule ۲۲۶ with its draft and examples Ketābxāne، Golāb، Ruznāme. The questions: ۸ بی‌پاسخ (L36, L48, L61–L66), none of the four shown. The rules screen: row ۲۲۶ after «۲۴۹ دستور دیگر را هم نشان بده», the list's own show-more button and the one thing clicked. The compound screen for روز loads. No page wider than its window. Every request but a GET was blocked, and none was made |

**Two gaps found on the live pages, not fixed here** (OPEN_QUESTIONS S61):
no screen sends a second word, so a compound by rule 226 is built through
the API only; and the rule's Persian explanation reads «از پیوندِ نام نام
ساخته می‌شود», with the «و» between two equal sides lost.

The site password was not used.

## 38. Every meaning sentence rewritten, with its examples on «معناها» — run 2026-12-05

The work of FINDINGS and DECISIONS 2026-12-05 (late night): every meaning
sentence the linguist had not decided on, rewritten the way the eight
approved samples do it, one sentence per meaning where a rule's own words
mean different things, each with its examples, their one-line explanations
and their sources, shown under the sentence on «معناها». On the project
lead's word («آره، همه را»), relayed the same day. Committed as `b22d890` on
`claude/meaning-sentences-examples`, pushed, and `main` fast-forwarded from
`3381223` and pushed; run from the branch's worktree with the main
checkout's host files and untracked `uv.lock` beside it, each checked
identical. The server ran `4faac04`'s code (§37). Migration 0012 adds two
nullable JSONB columns (the examples of a sentence, and of a decision on
one); no `.env` change, no data file, no corpus or search-index change.
**The rollback is `deploy` from `3381223` and restoring the backup below**:
the old code ignores the new columns, but only the backup brings back the
216 sentences as they were and the store at migration 0011.

| step | command | what it did |
|---|---|---|
| — | on the Mac, before | ruff, mypy and the whole pytest suite green, the live-database tests against a scratch Postgres included; vitest for «معناها» (11), tsc, oxlint, the web build; `tools/public_check.py --all` clean. The loader run twice against the scratch Postgres with three decided sentences in it: they stayed as they were, and the second run changed nothing. An independent Codex review found seven things and a second review of the fixes two more, all fixed (FINDINGS) |
| 0 | the dry run (`rsync -n -c --itemize-changes`, `deploy`'s options) | 21 files differ: the 20 the commit changed and `DEPLOY.md` (§37's record); nothing deleted |
| 1 | `pg_dump` on the server | `data/backups/db-before-meaning-examples-20261205.dump`, 804 KB, 15 tables listed by `pg_restore -l`; the store at migration 0011, 216 meaning sentences, all drafts, 0 decisions |
| 2 | `deploy/server.sh deploy` | the api and web images rebuilt and recreated, both healthy (72 s) |
| 3 | `deploy/server.sh migrate` | 0011 → 0012 |
| 4 | the linguist's decisions read again, right before the load | 0 decisions; all 216 sentences still drafts, so nothing he left could be overwritten |
| 5 | `deploy/server.sh meanings`, then `--apply` | the dry run: 11 added, 216 reworded, 0 kept, 0 withdrawn. Applied. A second dry run: 227 unchanged. The store: 227 drafts for 213 rules, every one with examples, 887 examples |
| 6 | `deploy/server.sh check` | all checks passed, corpus v22, `lexicon-20261111`, 43 questions, a generation of پر; the site answers 401 logged out |
| 7 | «معناها», through an SSH tunnel to the web container, headless Chromium at 1280 and 375 px | 227 cards for 213 rules (twelve rules with more than one card, rule ۱۵۶ with three), «از ۲۲۷ جمله، دربارهٔ ۰ جمله تصمیم گرفته‌اید» and the new help text on the four placeholders; 887 examples under their sentences, each with its explanation and its source line (his table of 2 December, the corpus count, Dehkhoda), 96 marked as not fitting; no raw brace in any card (the placeholders show as named marks). The page's own search for خمیدن finds rule ۱۵۶'s card with its one example and its note. No page wider than its window; no script error. Every request but a GET was blocked, and none was made |

The site password was not used.

## 39. A second word on the compound screen, so rule 226 reaches a page — run 2026-12-05

The work of FINDINGS and DECISIONS 2026-12-05 (later still): «واژه‌های
ترکیبی» takes an optional second word, so a compound by rule 226 (N-145,
nām + nām) is shown to a reader for the first time, and the two-sided rules'
Persian explanation names both sides («از پیوندِ نام و نام، نام ساخته
می‌شود»). Closes OPEN_QUESTIONS S61. Under the project lead's word for L28
(«آره، پیاده کن و ببر»), relayed the same day. Committed as `754685b` on
`claude/compound-second-word`, pushed, and `main` fast-forwarded from
`89a52b0` and pushed; run from the branch's worktree with the main checkout's
host files and untracked `uv.lock` beside it, each checked identical. The
server ran `b22d890`'s code (§38). No migration, no `.env` change, no data
file, no corpus or search-index change. **The rollback is `deploy` from
`89a52b0`.**

| step | command | what it did |
|---|---|---|
| — | on the Mac, before | ruff, mypy and the whole pytest suite green; vitest whole (two tests of other screens timed out at 5 s under load and passed alone), tsc, oxlint; `tools/public_check.py --all` clean. The rule pack rebuilt by `tools/build_rule_pack.py` changes eleven explanations and nothing else. The built app, run against the live API through the tunnel before the deploy: روز + نامه gave one row, روزنامه. An independent Codex review found two things (Back kept an unsent second word; the pair's sentence could stand above the previous answer), both fixed with tests that fail without the fix; a second review of the fixes found nothing |
| 0 | the dry run (`rsync -n -c --itemize-changes`, `deploy`'s options) | 12 files differ: the 11 the commit changed and `DEPLOY.md` (§38's record); nothing deleted |
| 1 | `pg_dump` on the server | `data/backups/db-before-compound-second-word-20261205.dump`, 859 KB, 15 tables listed by `pg_restore -l`; the store at migration 0012, 227 meaning sentences, all drafts, 0 decisions |
| — | through the tunnel, before | `/generate` at two steps with `limit=0`: خانه 3.9 s, 8.4 MB; دل 20.5 s, 43.5 MB. `/compound` for دل: the best thousand 3.8 s, the attested 1.5 s; روز with `partner=نامه` 0.18 s |
| 2 | `deploy/server.sh deploy` | the api and web images rebuilt and recreated, both healthy (34 s) |
| 3 | `deploy/server.sh meanings` and `questions` | nothing to do: 227 sentences unchanged, 0 decisions; 8 questions unchanged, 11 kept as answered. Neither applied |
| 4 | `deploy/server.sh check` | all checks passed, corpus v22, `lexicon-20261111`, 43 questions; the site answers 401 logged out |
| 5 | through the tunnel, after | خانه 3.7 s, 8.4 MB; دل 17.5 s, 43.5 MB — the same answers. `/compound` for دل 1.9 s and 1.7 s; روز + نامه 0.15 s; مرد alone has no N-145 row |
| 6 | the pages, through an SSH tunnel to the web container, headless Chromium at 1280 and 375 px | «واژه‌های ترکیبی»: the button «روز + نامه» opens `?word=روز&partner=نامه` with one request, the row روزنامه (نام, 123 texts) by N-145 and «دستورها از «روز» و «نامه» ۱ ترکیب می‌سازند و ۱ تای آن‌ها در پیکره آمده است»; the row's «راه ساخت» shows «از پیوندِ نام و نام…». دل alone: its two requests as before, 4,685 built, 202 attested. The rules screen: row ۲۲۶ reads «از پیوندِ نام و نام، نام ساخته می‌شود», the old wording nowhere. «معناها»: 227 cards, 887 examples. No page wider than its window, no script error. Every request but a GET was blocked, and none was made |

The site password was not used.

## 40. A rule's meanings by its base, or all of them as alternatives — run 2026-12-05

The work of FINDINGS and DECISIONS 2026-12-05 (last): a meaning sentence may
name the kinds of base it is for (`base_kinds`), the build page shows only the
accepted sentences that fit the base a word was built on, and where more than
one fits it lists them under «یکی از این معناها». «معناها» hides nothing: a
sentence with kinds says under it which base it is for. Of the twelve rules
with several meanings only rule 8 (N-106, ‑کم) is told apart by its base;
its two sentences carry `[nam, karnam]` and `[karbon_do]`. Closes
OPEN_QUESTIONS S62, under the project lead's word «هر دو راه با هم», relayed
the same day. Committed as `7607c9a` on `claude/meanings-by-base`, pushed, and
`main` fast-forwarded from `08b1411` and pushed; run from the branch's
worktree with the main checkout's host files and untracked `uv.lock` beside
it. The server ran `754685b`'s code (§39). Migration 0013 adds one nullable
column, `meaning_sentences.base_kinds`. No `.env` change, no corpus or
search-index change. **The rollback is `deploy` from `08b1411` and restoring
the backup of step 1.**

| step | command | what it did |
|---|---|---|
| — | on the Mac, before | ruff, mypy and the whole pytest suite green; vitest whole (two tests of other screens timed out under load and passed alone), tsc, oxlint; `tools/public_check.py --all` clean. An independent Codex review found one thing: a card opened before the kinds changed could still accept the sentence. Fixed: the decision now carries the kinds the card showed (`draft_base_kinds`) and a stale one is refused with 409, with tests that fail without the fix. A second review found the docs claiming the compound and analysis screens show meanings, which they do not yet; the wording was narrowed |
| 0 | the dry run (`rsync -n -c --itemize-changes`, `deploy`'s options) | 24 files differ: the 23 the commit changed and `DEPLOY.md` (§39's record); nothing deleted |
| 1 | `pg_dump` on the server | `data/backups/db-before-meanings-by-base-20261205.dump`, 859 KB, 15 tables listed by `pg_restore -l`; the store at migration 0012, 227 meaning sentences, all drafts, 0 decisions |
| 2 | `deploy/server.sh deploy` | the api and web images rebuilt and recreated, both healthy (86 s) |
| 3 | `deploy/server.sh migrate` | 0012 → 0013 |
| 4 | `deploy/server.sh meanings`, then `meanings --apply` | the project lead's decisions counted right before: 0. The dry run: 0 added, 2 reworded (N-106's two sentences, which gain their kinds), 225 unchanged. Applied; a second dry run: 227 unchanged. The store: 227 drafts, two with kinds, `["nam","karnam"]` and `["karbon_do"]` |
| 5 | `deploy/server.sh check` | all checks passed; the site answers 401 logged out |
| 6 | a test acceptance on a throwaway database, on the Mac | a scratch Postgres in its own container, the 227 sentences loaded, four accepted (N-106's two, N-068's «جایی…» and «هنگام…»); the API run against it answered `/generate` for زور, خواندن and دانش. کمزور (on the noun) got only «کسی یا چیزی که زور کم دارد», کمخوان (on the present stem) only «کسی یا چیزی که کم می‌خواند», دانشگاه both of N-068's as alternatives. The live store was not touched; the container was removed afterwards |
| 7 | the pages, through an SSH tunnel to the web container, headless Chromium at 1280 and 375 px | «معناها»: 227 cards, 887 examples, exactly two with a base line («…که نام یا کارنام باشد.», «…که کنون‌کاربن باشد.»). The build page for زور, live: 84 words in 1.5 s, no meaning line, since nothing is accepted. The same page given step 6's answers in place of the live ones: کمزور and کمخوان one sentence each, no lead line; دانشگاه «یکی از این معناها:» over a list of two. No page wider than its window, no script error. Every request but a GET was blocked, and none was made |

The site password was not used.

## 41. The linguist's questions cleaned up by his own rules — run 2026-12-06

The work of DECISIONS and FINDINGS 2026-12-06: L61, L63, L64 and L65
withdrawn as settled by his rules 24, 18, 12, 21 and 23; L67, L67b and L68
added; the program now joins the vocative «ای» (rule 12), leaves «az in Ruy»
apart (rule 21) and capitalises a verse line only at the poem's start and
after a full stop (rule 24). On the project lead's word «Ja, bereinigen»,
relayed from HQ the same day. Committed as `872d133` on `main` and pushed,
then `979a631` (L68's table: «بی‌تغییر» in two empty cells, seen empty on the
phone). The server ran `8d8ee25`'s code (§40). No migration, no `.env`
change, no data file, no corpus or search-index change. **The rollback is
`deploy` from `8d8ee25` and restoring the backup of step 1**; the questions
alone go back by restoring it.

| step | command | what it did |
|---|---|---|
| — | on the Mac, before | ruff, mypy and the whole pytest suite green; `tools/public_check.py --all` clean; the gold check and `tools/behnevis_questions.py` run on the poems' documents exported from the Mac's index (FINDINGS 2026-12-06) |
| 1 | `pg_dump` on the server | `data/backups/db-before-questions-cleanup-20261206.dump`, 859 KB, 15 tables listed by `pg_restore -l` |
| 2 | `deploy/server.sh deploy` | api and web rebuilt and recreated, healthy (63 s) |
| 3 | `deploy/server.sh questions`, then `--apply`, then again | dry run: 3 added (L67, L67b, L68), 2 unchanged (L62, L66), 13 kept as answered, 4 withdrawn (L61, L63, L64, L65); applied; the second dry run: 5 unchanged, nothing to do. After `979a631` and a second `deploy`: L68 reworded, applied, then 5 unchanged |
| 4 | `deploy/server.sh check` | all checks passed, corpus v22, `lexicon-20261111`, 46 questions; the site answers 401 logged out |
| 5 | the questions screen, through an SSH tunnel to the web container, headless Chromium at 1280 and 375 px | «۵ بی‌پاسخ», «پرسش ۱ از ۵» to «۵ از ۵»: L62, L66, L67, L67b, L68, each table drawn (a block per row on the phone), no page wider than its window. Every request but a GET was blocked, and none was made |
| 6 | the public address, logged out | 401 on `/questions` |

The site password was not used.

## 42. «نسخه ۲», the Daneshnameh comparison and the questions reworked for it — run 2026-12-11

The work of DECISIONS and FINDINGS 2026-12-11: the writing rules of the
linguist's «نسخه ۲» with its numbers on every screen, the new page
`/texts/compare` (the program's Behnevis beside the AI Latin of ten
Daneshnameh pages, every difference sorted by the rule that decides it), and
the questions L62, L66 and L67 reworked, L70 added. On the project lead's word
«Ja, veröffentlichen», relayed from HQ the same day. `main` fast-forwarded to
`9db4bcd` and pushed; the server ran `979a631`'s code (§41; `96a224c` after it
changed only the docs). No migration, no
`.env` change, no data file, no corpus or search-index change: the sample is
`rules/behnevis_second_reading.yaml`, carried with the code. **The rollback is
`deploy` from `96a224c` and restoring the backup of step 1**; the questions
alone go back by restoring it.

| step | command | what it did |
|---|---|---|
| — | on the Mac, before | ruff, mypy, the whole pytest suite (4,431 passed) and the web's lint, typecheck and vitest green; `tools/public_check.py --all` clean; the gold check (590 of 766) and `tools/behnevis_questions.py` clean; a Codex review of the whole branch, its eight findings fixed |
| 1 | `pg_dump` on the server | `data/backups/db-before-edition2-20261211.dump`, 862 KB, 15 tables listed by `pg_restore -l` |
| 2 | `deploy/server.sh deploy` | api and web rebuilt and recreated, healthy (77 s) |
| 3 | `deploy/server.sh questions`, then `--apply`, then again | dry run: 1 added (L70), 3 reworded (L62, L66, L67), 2 unchanged (L67b, L68), 13 kept as answered, nothing withdrawn; applied; the second dry run: 6 unchanged, nothing to do |
| 4 | `deploy/server.sh check` | all checks passed, corpus v22, `lexicon-20261111`, 47 questions; the site answers 401 logged out |
| 5 | the pages, through an SSH tunnel to the web container, headless Chromium at 375 and 1280 px | `/texts/compare`: the caveat «نسخهٔ هوش مصنوعی مرجع نیست» before the figure, «۸۷۵ واژه از ۱٬۵۷۲» (55.7 %), three columns at 1280; `/questions`: «۶ بی‌پاسخ», L62, L66, L67 and L70 in their new wording; the reading screen (Golestan, دیباچه): «دستور ۱۱» on «را» in the word panel, the API's notes carrying «نسخه ۲»'s numbers (3b as 4, 17 as 18). **L66 stood 1,005 px wide on the phone**: its quoted prayer, fifteen Latin words, could not wrap |
| 6 | fix, `b7f5fc5`: a Latin run of four words or more may wrap; Codex review of the commit (no finding); pushed, `deploy/server.sh deploy`, `check` | every page above 375 px wide; the prayer wraps in its own order (its full stop measured right of its last word) |
| 7 | the public address, logged out | 401 on `/texts/compare` and `/questions` |

Every request but a GET was blocked in the browser, and none was made. The
site password was not used, so the login itself was not seen; the pages were
read from the same web and api containers the login leads to.

## 43. Old joined spellings read as two words, the shadda doubled, and L71 — run 2026-12-12

The work of DECISIONS and FINDINGS 2026-12-11 (later): «به» written into the
next word (بفعل) and «است» into the word before (آنست) are read as two words
where the corpus counts say so, and a letter the shadda marks is written
twice (امّا *ammā*); question L71 added. On the project lead's word «Ja,
veröffentlichen», relayed from HQ. `main` fast-forwarded to `2eace69` and
pushed; the server ran `b7f5fc5`'s code (§42; `10c866d` after it changed only
the docs). No migration, no `.env` change, no corpus or search-index change.
**One new data file**: `behnevis-counts-v22.json`, the corpus counts the v22
model was built from, beside `behnevis-v22.json`; without it the reading
screen splits nothing and writes as before. **The rollback is `deploy` from
`10c866d` and restoring the backup of step 2**; the file may stay, since the
old code does not read it.

| step | command | what it did |
|---|---|---|
| — | on the Mac, before | ruff, mypy and the whole pytest suite green; `tools/public_check.py --all` clean; the comparison (875 → 957 of 1,572), the gold check (583 → 587 of 766) and the Golestan preface measured before and after; two Codex reviews, fourteen findings fixed |
| 1 | `rsync` of the one file, with the options `data` uses | `data/behnevis-counts-v22.json`, 8.4 MB, sha256 `70a0e7da…` on both sides; the server's `behnevis-v22.json` checked identical (sha256 `c8320efd…`) to the Mac copy the counts were built with. Sent alone, not with `data`, because the Mac checkout that runs `data` holds the v17 files, and the v22 ones live in a second checkout |
| 2 | `pg_dump` on the server | `data/backups/db-before-joined-spellings-20261212.dump`, 864 KB, 15 tables listed by `pg_restore -l` |
| 3 | an `rsync -n --itemize-changes` of `deploy`, then `deploy/server.sh deploy` | the dry run would delete only `uv.lock`, an untracked file an earlier deploy carried and the build does not read; api and web rebuilt and recreated, healthy (61 s) |
| 4 | `deploy/server.sh questions`, then `--apply`, then again | dry run: 1 added (L71), 6 unchanged, 13 kept as answered, nothing withdrawn; applied; the second dry run: 7 unchanged, nothing to do |
| 5 | `deploy/server.sh check` | all checks passed, corpus v22, `lexicon-20261111`, 48 questions; the site answers 401 logged out; the api started once (no restart) |
| 6 | the pages, through an SSH tunnel to the web container, headless Chromium at 375 px | `/texts/compare`: «۹۵۷ واژه از ۱٬۵۷۲» (60.9 %), «بفعل» as *be feˈl*, «آنست» as *ān ast*; `/questions`: «۷ بی‌پاسخ», L62, L66, L67, L67b, L68, L70 and L71 (L71 «در انتظار پاسخ»); every page 375 px wide |
| 7 | the public address, logged out | 401 on `/texts/compare` and `/questions` |

Every request but a GET was blocked in the browser, and none was made. The
site password was not used.

## 44. The program's own share of the Daneshnameh differences, steps 1–4 — run 2026-12-12

The work of FINDINGS and DECISIONS 2026-12-12: a bank reading the marked
corpus rejects gives way to the verb by place, a guess for a missing word
keeps to shapes the bank attests, the unmarked ezafe from the sentence
(question L72 added), the verbal noun as one word (rule 7) and a noun's
capital for a word the bank lacks by its place (rule 3b). On the project
lead's word «Ja, live stellen», relayed from HQ. `main` fast-forwarded to
`2079ce2` and pushed; the server ran `3b8c4e6`'s code (§43; the commits
after `2eace69` changed only the docs). No migration, no `.env` change, no
data file, no corpus or search-index change. **The rollback is `deploy` from
`3b8c4e6` and restoring the backup of step 1**; L72 alone goes back by
restoring it.

| step | command | what it did |
|---|---|---|
| — | on the Mac, before | ruff and the whole pytest suite green; `tools/public_check.py --all` clean; the comparison (957 → 993 of 1,572), the gold check (587 → 604 of 766; 594 → 611 with metre labels, no line worse), the Golestan preface and 16 documents measured before and after each step; Codex reviews of every step, every finding fixed or measured and recorded |
| 1 | `pg_dump` on the server | `data/backups/db-before-step4-20261212.dump`, 864 KB, 15 tables listed by `pg_restore -l` |
| 2 | an `rsync -n --itemize-changes` of `deploy`, then `deploy/server.sh deploy` | the dry run: only the branch's files changed, nothing deleted, and the Mac checkout's untracked `uv.lock` carried (the build does not read it); api rebuilt and recreated, healthy (76 s) |
| 3 | `deploy/server.sh questions`, then `--apply`, then again | dry run: 1 added (L72), 7 unchanged, 13 kept as answered, nothing withdrawn; applied; the second dry run: 8 unchanged, nothing to do |
| 4 | `deploy/server.sh check` | all checks passed, corpus v22, `lexicon-20261111`, 49 questions; the site answers 401 logged out |
| 5 | the page, through an SSH tunnel to the web container, headless Chromium at 375 px | `/texts/compare`: «برنامه ۹۹۳ واژه از ۱٬۵۷۲» (63.2 %), *Joftbudan va Tāqbudan … Derāzbudan* in the verbal-noun paragraph; the page 375 px wide |
| 6 | the public address, logged out | 401 on `/texts/compare` and `/questions` |

Every request but a GET was blocked in the browser, and none was made. The
site password was not used, so the login itself was not seen; the page was
read from the same web and api containers the login leads to.

## 45. Word formation leaves Arabic words alone, and L73 — run 2026-12-13

The work of FINDINGS and DECISIONS 2026-12-13: a reading the data marks
Arabic (a letter only Arabic words use, or Dehkhoda's «از ع» tag; Dehkhoda
calling it Old Persian lifts the letter) leaves word formation in the one
gate, and the build, take-apart and compound screens say why; question L73
added. On the project lead's word «Ja, live stellen», relayed from HQ. `main`
fast-forwarded to `e7a0bed` and pushed; the server ran `2079ce2`'s code (§44;
the commits after it to `a105942` changed only the docs). No migration (the
store stays at 0013), no `.env` change, no data file, no corpus or
search-index change: the derivations and word-types indexes of corpus v22
still hold forms built from the marked readings until the next corpus build.
**The rollback is `deploy` from `a105942` and restoring the backup of step
1**; L73 alone goes back by restoring it.

| step | command | what it did |
|---|---|---|
| — | on the Mac, before | ruff and the whole pytest suite green (4,518 passed), the web tests green (556), `tools/public_check.py --all` clean; before and after measured with `tools/measure_arabic_exclusion.py`; the comparison (993 of 1,572), the gold check (604 / 611 with metre labels) and the rule pack's examples (151 of 193) the same byte for byte; two Codex reviews, every finding fixed |
| 1 | `pg_dump` on the server | `data/backups/db-before-arabic-20261213.dump`, 865 KB, 15 tables listed by `pg_restore -l`; the store at migration 0013 |
| 2 | an `rsync -n --itemize-changes` of `deploy`, then `deploy/server.sh deploy` | the dry run: only the branch's files and the docs after §44 changed, nothing deleted; api and web rebuilt and recreated, healthy (74 s), started once, no restart |
| 3 | `deploy/server.sh questions`, then `--apply`, then again | dry run: 1 added (L73), 8 unchanged, 13 kept as answered, nothing withdrawn; applied; the second dry run: 9 unchanged, nothing to do |
| 4 | `deploy/server.sh check` | all checks passed, corpus v22, `lexicon-20261111`, 50 questions; the site answers 401 logged out |
| 5 | the pages, through an SSH tunnel to the web container, headless Chromium at 375 px | `/build?word=حق‌دار`: «از حقدار ۰ واژه ساخته می‌شود» and «این واژه عربی است، و واژه‌سازی به واژه‌های عربی کاری ندارد…»; `/explain?word=حق‌دار`: *haqqdār* with the same sentence; `/questions`: «۹ بی‌پاسخ», L73 ninth of nine, «در انتظار پاسخ», «پیشنهاد ما» shown; `/texts/compare`: «برنامه ۹۹۳ واژه از ۱٬۵۷۲» (63.2 %); every page 375 px wide |
| 6 | the public address, logged out | 401 on `/build`, `/texts/compare` and `/questions` |

Every request but a GET was blocked in the browser, and none was made. The
site password was not used, so the login itself was not seen; the pages were
read from the same web and api containers the login leads to. The build
screen's last line says the corpus was not available for a word that builds
nothing (OPEN_QUESTIONS S65); it did so before for any such word.

## 46. Short, frequent words read by their sentence, and L74 — run 2026-12-14

The work of FINDINGS and DECISIONS 2026-12-13 *later*: fixed rules over the
sentence decide کی, کم, چرا, درد, جهان, کند and کنند before the reading
model's counts (`rules/sentence_readings.yaml`), eleven function words take
the marked corpus's reading, and کردن's forms come first among what the
stems build; questions L74 and L74b added. On the project lead's word «Ja,
live stellen», relayed from HQ. `main` fast-forwarded to `eee6bc0` and
pushed; the server ran `e7a0bed`'s code (§45; `de4da48` changed only the
docs). No migration (the store stays at 0013), no `.env` change, no data
file, no corpus or search-index change. **The rollback is `deploy` from
`de4da48` and restoring the backup of step 1**; L74 and L74b alone go back
by restoring it.

| step | command | what it did |
|---|---|---|
| — | on the Mac, before | ruff green and the whole pytest suite green on `eee6bc0` (4,535 passed, in the branch's worktree, which has no `.env`; run in the Mac checkout, its `.env` points the tests at the real data and they stall, so that run was stopped — the tree is the same commit); `tools/public_check.py --all` clean in the Mac checkout; the comparison (993 → 1,011 of 1,572), the gold check (604 → 611; 611 → 618 with metre labels), the Golestan preface and 16 documents measured after each group, 170 changed words read; two Codex reviews, findings fixed or recorded as limits. Web code unchanged |
| 1 | `pg_dump` on the server | `data/backups/db-before-sentence-20261214.dump`, 866 KB, 15 tables listed by `pg_restore -l`; the store at migration 0013 |
| 2 | an `rsync -n --itemize-changes` of `deploy`, then `deploy/server.sh deploy` | the dry run: only the branch's files and `docs/DEPLOY.md` (§45) changed, nothing deleted; api and web images built, api recreated, healthy (62 s in all), started once, no restart; web unchanged and not recreated |
| 3 | `deploy/server.sh questions`, then `--apply`, then again | dry run: 2 added (L74, L74b), 9 unchanged, 13 kept as answered, nothing withdrawn; applied; the second dry run: 11 unchanged, nothing to do |
| 4 | `deploy/server.sh check` | all checks passed, corpus v22, `lexicon-20261111`, 52 questions; the site answers 401 logged out |
| 5 | the server's own reading model, in the api container | «دیروز با که و کی رفتی؟» → *diruz bā ke va key rafti* (*key* from the sentence rule); «سرم درد می‌کند» → *Dard*; «ندانست چه کند» → *konad*. No screen takes a free line, so this is the model the reading screen uses, not the screen |
| 6 | the pages, through an SSH tunnel to the web container, headless Chromium at 375 px | `/texts/compare`: «برنامه ۱٬۰۱۱ واژه از ۱٬۵۷۲» (64.3 %); `/questions`: «۱۱ بی‌پاسخ», L74 tenth and L74b eleventh of eleven, «در انتظار پاسخ», «پیشنهاد ما» shown, the question's table as stacked rows; every page 375 px wide |
| 7 | the public address, logged out | 401 on `/texts/compare` and `/questions` |

Every request but a GET was blocked in the browser, and none was made. The
site password was not used, so the login itself was not seen; the pages were
read from the same web and api containers the login leads to.

## 47. The seven sentence rules — run 2026-12-14; the recounted reading model — prepared, NOT run

**Part 1, the code, is live. Part 2, the model, is not**: it waits for the two
decisions of a reader below. On the project lead's word «ja, veröffentlichen»,
given in HQ. `main` fast-forwarded to `dae0e74` and pushed to `public`; the
server ran `eee6bc0`'s code (§46; `8fad15a` and `ac2fc51` changed only docs).

What came out of part 1:

| step | what it did |
|---|---|
| before | the whole pytest suite with the real lexicon (`MURFULU_LEXICON_PATH`): one failure, `tests/test_golden_examples.py` for N-075, which fails on `ac2fc51` as well and has nothing to do with these rules; without the lexicon that test is skipped |
| 1–3 | a fast-forward from `ac2fc51`; `public_check.py --all` printed nothing; pushed |
| 4 | `data/backups/db-before-seven-fixes-20261214.dump`, 869 KB, 15 tables |
| 5 | the dry run named the branch's files and the docs, nothing deleted, no `uv.lock`; the deploy took 77 s, api recreated and healthy, no restart; web not recreated |
| 6 | 11 unchanged, 13 kept as answered, nothing to add or withdraw |
| 7 | all checks passed, corpus v22, `lexicon-20261111`, 52 questions; 401 logged out on `/`, `/texts/compare` and `/questions` |
| 8 | at 375 px through the tunnel: «برنامه ۱٬۰۱۴ واژه از ۱٬۵۷۲» (64.5 %); `/questions` and `/` load; every page 375 px wide, no console error; nothing but GET requests |
| and | one sentence per fix in the api container, all as the rule book wants it and all different with the old code: *Hame aālam azust*, *Dasturhāyé Zabānrā xāndim*, *Be če Kāri?*, *Hič Pulí nadāram*, *Če Gunhāyí didi?*, *In Ketābhā az āné man hastand*, *Gozašteazin, u āmad* |

The gold check was not run again on the server. As in §46, the site password
was not used, so the login itself was not seen.

The plan as it was written before the run:

It brings the branch `claude/reading-model-duplicates-c1c160` live: the reading
model that counts a reading listed twice by case (FINDINGS 2026-12-14) and the
seven fixes to the sentence rules (FINDINGS 2026-12-14 *later*). Code and one
data file; no migration, no `.env` change, no new question, no corpus or
search-index change, web code unchanged.

**The two parts do not depend on each other.** The new code was measured with
the model file that is live now: gold check 630 of 766 (637 with metre),
Daneshnameh 1,014. So the code goes first, and the model follows when the
readers' decisions are in it.

**Before: two decisions by a reader**, on the reading screen, each with
"everywhere": مو *Mu* and برند *Barand*. Without them the new model writes *Mow*
and *Borand*, which are right today. No session sets them.

### Part 1: the code

On the Mac, in the main checkout, on `main`:

| step | command | what must come out |
|---|---|---|
| 1 | `git fetch public`, then `git rev-parse main public/main` | the same commit twice, `ac2fc51`. If `main` has moved: rebase the branch, run the whole suite and the measurements again |
| 2 | `git merge --ff-only claude/reading-model-duplicates-c1c160`, then `python tools/public_check.py --all` | a fast-forward; the check prints nothing |
| 3 | `git push public main` | the remote `public` is the repository; `origin` is the old private one and stays as it is |
| 4 | `pg_dump` on the server, as in §46 step 1 | `data/backups/db-before-seven-fixes-DATE.dump`, its tables listed by `pg_restore -l` (a precaution: nothing here writes to the database) |
| 5 | an `rsync -n --itemize-changes` with `deploy`'s options, then `deploy/server.sh deploy` | the dry run names only the branch's files and `docs/`. An untracked `uv.lock` in the checkout would be carried along; the build does not read it |
| 6 | `deploy/server.sh questions` (dry run only) | nothing to add or withdraw |
| 7 | `deploy/server.sh check` | all checks passed, corpus v22, `lexicon-20261111`; the site answers 401 logged out |
| 8 | `/texts/compare`, through an SSH tunnel to the web container, at 375 px, GET requests only | «برنامه ۱٬۰۱۴ واژه از ۱٬۵۷۲» |

### Part 2: the model, with the readers' picks

| step | command | what must come out |
|---|---|---|
| 1 | `deploy/server.sh proposals` | `data/behnevis-proposals.jsonl` on the Mac, no longer empty; مو and برند are in it as decisions for every like place |
| 2 | copy `behnevis-metre-v22.json` from the checkout that holds the v22 files into `data/` | the metre labels do not depend on the model; measuring with metre needs them beside it |
| 3 | the build, below | under ten minutes; the log says "decisions for every like place: 2 learned" or more (it said 0 in the trial build without picks), 18,791 answered places plus the picks |
| 4 | the measurements, below | gold check 632 (639 with metre), Daneshnameh 1,014, or a difference that a reader's pick explains word by word; مو *Mu*, برند *Barand*, دم *Dam* |
| 5 | `shasum -a 256 data/behnevis-v22.json data/behnevis-counts-v22.json` | the counts are `70a0e7da…`, as on the server, so only the model is sent |
| 6 | on the server, in `data/`: `sha256sum behnevis-v22.json`, then `cp -p behnevis-v22.json backups/behnevis-v22-c8320efd.json` | `c8320efd…`, the live model, kept as the rollback |
| 7 | `rsync` of `data/behnevis-v22.json` alone, with the options `data` uses | the same sha256 on both sides. Not `deploy/server.sh data`: that sends every file the server's environment names |
| 8 | nothing to restart | the api sees the file's new date and reads it at the next text |
| 9 | `deploy/server.sh check`; in the api container «هر دم از راه رسید», «مو», «برند», «همه عالم از اوست» | all checks passed; *Har Dam az Rāh resid* (*Dom* until now); *Mu*; *Barand*; … *azust* |

The build (docs/ENGINEERING.md, *Automatic Behnevis*; it reads the Mac's own
stack and writes only under `data/`):

```
docker run --rm --network murfulu_default \
  -e MURFULU_ELASTICSEARCH_URL=http://elasticsearch:9200 \
  -e MURFULU_LEXICON_PATH=/w/data/lexicon-20261111.sqlite -e PYTHONPATH=/w/src \
  -v "$PWD":/w:ro -v "$PWD/data":/w/data -w /w --entrypoint python \
  murfulu-api:latest tools/build_behnevis.py v22
```

The measurements. `DOCUMENTS.json` holds the corpus documents of the gold
check's three poems, as the index stores them: `ganjoor:hafez:2244`,
`ganjoor:khayyam:1184`, `ganjoor:saadi:10463` (`tools/behnevis_sample.py` says
how to export them). `MURFULU_BEHNEVIS_METRE=off` before the first command
gives the number without metre labels.

```
export PYTHONPATH=src MURFULU_LEXICON_PATH=data/lexicon-20261111.sqlite \
  MURFULU_BEHNEVIS_PATH=data/behnevis-v22.json
.venv/bin/python tools/measure_behnevis_gold.py run DOCUMENTS.json --out RUN.json
.venv/bin/python -c "from murfulu.behnevis import second_reading, serve
t = second_reading.run(serve.loaded())['totals']; print(t['same'], 'of', t['words'])"
.venv/bin/python tools/evaluate_behnevis.py v22 > data/behnevis-eval-v22.md
```

**The rollback.** The code: `deploy` from `ac2fc51`. The model: copy
`backups/behnevis-v22-c8320efd.json` back over `data/behnevis-v22.json`, with
`cp` without `-p`, so the date is new and the api reads it. Either part goes
back alone.

**After part 2:** replace "prepared, NOT run" here with the date and what came
out; take S67's first point off OPEN_QUESTIONS; commit the new
`data/behnevis-eval-v22.md`. The list of unsure spellings
(`behnevis-unsure-v22.json`) was measured with the old model; measuring it
again needs new offline suggestions too, so it is work of its own.

## 49. A document to write in, in the questions section — run 2026-12-24

**Live since 2026-12-24, from the branch's worktree at `ebf7ec2`. In `main` and on
`public` since the same day**, on the project lead's word given after the release:
a fast-forward from `c3d357c`, no new deploy. The warnings below were written
before that and now hold only for a branch that does not have this one, such as
the branch of §48: it takes in `main` before it is released.

What came out:

| step | what it did |
|---|---|
| before | the final Word file loaded into the production images on the Mac, behind a password wall like the site's, and read from top to bottom at 1280 and 375 px. The loader's counts are those of the file counted without it: 963 lines, 864 with text, 24 tables of which 7 are answer boxes, 805 cells. An answer typed into all seven boxes and the answer column of all five lists, by mouse and by touch, in Chromium and in WebKit, is in the export; the export has 24 tables and 805 cells |
| 1–3 | `c3d357c` and `b6f7e68`; the public check printed nothing; the dry run: 81 files, nothing deleted, the same list right before step 5 |
| 4 | `data/backups/db-before-documents-20261224.dump`, 870 KB, 15 tables; the store at 0013 |
| 5 | 75 s; api and web recreated and healthy, no restart; db, elasticsearch, caddy and the tunnel not recreated |
| 6 | 0013 → 0014 |
| 7, 8 | the dry run with the counts above, "in order", new; then "written"; the list says "as loaded", 1 version, and `--as changes` "Nothing was changed" |
| 9 | all checks passed, corpus v22, `lexicon-20261111`, 52 questions; 401 logged out |
| 10 | through the tunnel at 1280 and 375 px: the document's line at the top, «۱۱ بی‌پاسخ» under it as before; the document with 24 tables, 805 cells and 864 lines with text; never wider than the screen; no console error, no other host, no request but GET, and none was tried |
| 11 | 401 on `/`, `/questions`, the document's address, `/api/documents` and the document in the API |
| 12 | the four copied files are gone from the worktree. Questions, answers, feedback and meaning sentences are as many as before (52, 14, 18, 227) |

The site password was not used, so the login itself was not seen, and nobody has
written on the live page yet.

Two things for the next check of this kind: Playwright's WebKit does not answer
a password prompt, on no page of the site, so it needs the login as a header; and
two taps on the same spot of the screen within half a second are a double tap,
which a script does and a hand between two tables does not.

The plan as it was written before the run:

It brings the branch `claude/question-document-page-aeee51` live: the screen
`/questions/document/<slug>`, its line on the questions screen, the API under
`/documents`, and the two tools that load a Word file and take out what was
written (FRONTEND, *The document screen*; FINDINGS and DECISIONS 2026-12-24).
Python, web code and **migration 0014**, which only adds two tables
(`documents`, `document_revisions`); nginx takes requests up to 5 MB now, since
its own limit of 1 MB is below the API's 4 MB. No `.env` change, no data file,
no question, no corpus, model or search-index change; no rule and no reading
changes.

**The project lead's word (2026-12-24, relayed from HQ) covers this page and one
document, live in the app. It does not cover merging into `main`, pushing to
`public`, the branch of §48, or any word, reading or rule.** So the release runs
from the branch's own worktree, as in §22, and `main` and `public` stay where they
are. The number 48 is the release of the branch `claude/behnevis-3-build-0852e7`;
that branch is not in this one and neither needs the other: the two share only
`deploy/server.sh` and the docs.

**Until the branch is merged, a `deploy` from `main`, or from any branch without
this one, takes the page away.** `deploy` makes the server's files those of the
tree it runs in. The two tables and everything written would stay, the old code
does not read them; the page is back with the next `deploy` that has it. Whoever
releases next merges this branch first or builds on it. §48 as well.

What was found on 2026-12-24, reading only:

- `main` is `c3d357c`, `public/main` is `b6f7e68`; the branch is `main` and its own
  commits, nothing of `main` is missing in it.
- The server's files are those of `dae0e74` (§47) byte for byte, and so are the 254
  Python, YAML and JSON files in the running api container; the web container
  serves the same assets as a build of `main`. `dae0e74` is in `main`, so nothing
  live is lost. The store is at 0013, and last night's backup is there.
- A deploy from a worktree needs **four** files copied from the main checkout, not
  only the two host files: without `deploy/cloudflared/config.yml` the first dry run
  wanted to delete it on the server, and the tunnel would not have come up again
  after its next start; `uv.lock` would have gone too. With all four: 81 files sent,
  nothing deleted, namely the 77 this branch changes, and `deploy/backup-db.sh`,
  `docs/BACKLOG.md`, `docs/BEHNEVIS_REMAINING_CAUSES.md` and
  `src/murfulu/behnevis/writing.py` (a condition for the type checker that leaves
  no word out, `b6f7e68`), which `main` has and the server not yet.
- A Persian title and line reach the container as they are typed, and so does the
  Word file through the pipe.

On the Mac, in the worktree `.claude/worktrees/question-document-page-aeee51`:

| step | command | what must come out |
|---|---|---|
| 1 | `git fetch public`, then `git rev-parse main` and `git rev-parse public/main`; `git status --short`; `python tools/public_check.py --all` | `c3d357c` and `b6f7e68`; nothing but `?? uv.lock`; nothing. If `main` has moved: rebase the branch, run the whole suite again, and begin again |
| 2 | copy `deploy/host.env`, `deploy/ssh_config`, `deploy/cloudflared/config.yml` and `uv.lock` from the main checkout, where they are not there yet | the first three are ignored by git (`git check-ignore`); `uv.lock` is not, so never `git add -A` here |
| 3 | `rsync -azcn --itemize-changes` with `deploy`'s own options, again, right before step 5 | as above: the same files, **no line with `*deleting`**. Anything else means that somebody released in between: stop |
| 4 | `pg_dump` on the server, as in §46 step 1 | `data/backups/db-before-documents-DATE.dump`, 15 tables listed by `pg_restore -l`; the store at migration 0013 |
| 5 | `deploy/server.sh deploy` | api and web rebuilt and recreated, healthy; db, elasticsearch, caddy and the tunnel not recreated |
| 6 | `deploy/server.sh migrate`, right after it | 0013 → 0014. Until then the questions screen works and shows no document |
| 7 | `deploy/server.sh document FILE.docx --slug NAME --title "…" --line "…"` | the dry run: the counts of lines, tables, answer boxes and cells, "every paragraph, cell and answer box is there, in order", `new /questions/document/NAME`, "nothing written". **The slug is the address that is shared: it does not change afterwards** |
| 8 | the same with `--apply`, then `deploy/server.sh document-export` | "written"; the list names the document, "as loaded", 1 version |
| 9 | `deploy/server.sh check` | all checks passed, corpus v22, `lexicon-20261111`; the site answers 401 logged out |
| 10 | through an SSH tunnel to the web container, headless Chromium at 1280 and 375 px, **every request but a GET blocked** | `/questions` has the document's line at the top and the questions under it; the document opens, no console error, no request to another host, 375 px wide. Only look: a letter typed there is a version in the linguist's document |
| 11 | the public address, logged out | 401 on `/questions/document/NAME` and on `/api/documents/NAME` |
| 12 | delete the four copied files from the worktree | `git status --short --ignored` names none of them; the originals in the main checkout are untouched |

**Writing is tried on the Mac's test stack, not on the server.** There is no
command that removes a document, on purpose, and a second one would stand on the
linguist's questions screen.

**After the linguist has written:** `deploy/server.sh document-export NAME --as
changes` lists every answer, cell and sentence that is not as it was, with its
place; `--as docx` gives the whole document as a Word file.

**A newer Word file** goes over the same way (steps 7 and 8, with the copied files
of step 2). If somebody has written in the document, the load is refused and says
how many places; with `--replace-edited` the written text stays as a version, but
the new text does not contain it. Export first.

**The rollback.** Before anybody has written: `deploy` from the main checkout, on
`c3d357c`; the two tables may stay, the old code does not read them. Once somebody
has written, first `document-export NAME --as docx` and `--as changes` from this
worktree into files on the Mac, then the same `deploy`. Taking the tables away (`alembic downgrade 0013`) is not
needed, and it refuses as long as something is written. Restoring the backup of
step 4 would take away whatever else was answered since: only if the store
itself is damaged.

**What ran before this was written**, all on the Mac: ruff, mypy, the whole pytest
suite, vitest (657), the browser tests (87 passed; 101 need the corpus or do not
apply to the size, as before; the document's own once more after the last change
to its screen), the rules of saving on Postgres 16.6 as well, both
production images built and run together behind a password wall like the site's:
migrations from nothing to 0014, load, 401 without the password, three browsers
writing at once with the api restarted in between. Codex reviewed the whole change,
then the server, the web code and the file tools each on their own, then the
fixes; every real finding is fixed. **Not tried:** a real iPad or iPhone; the
engine of Safari was, at both sizes.
