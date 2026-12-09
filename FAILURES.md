# Failures

What broke, what we tried, and what fixed it. Newest first.

## 2026-12-09: Second try failed because Docker had no network addresses left

**What happened.** On the faster network, the moto image downloaded in 9 minutes and the task image built. Then `runs-tuning/smoke-B-moto-9727-r2` failed with `failed to create network ... all predefined address pools have been fully subnetted`. Docker had 32 networks, 24 of them unused leftovers from other projects on this machine. Docker's default address pools hold only about 30 networks, and each Harbor trial needs one more. The agent never started; nothing was billed.

**Fix.** With the user's OK, `docker network prune -f` removed the 24 unused networks (32 → 8). The lasting fix, if this machine keeps many Compose projects, is larger address pools in `/etc/docker/daemon.json`. Rerun: `runs-tuning/smoke-B-moto-9727-r3`.

## 2026-12-09: First Harbor run never reached Pi, because the image download failed

**What happened.** The smoke run (`runs-tuning/smoke-B-moto-9727`, Pi 1.8.0 on `qwen/qwen3.7-flash`, task `getmoto__moto-9727`) spent 28 minutes building the task environment, then failed with `RuntimeError: Docker compose command failed`. The base image `swerebench/sweb.eval.x86_64.getmoto_1776_moto-9727` is 1.38 GB compressed. The build log shows layers at 289 of 332 MB and 187 of 592 MB when connections to Docker Hub timed out (`read: connection timed out`), and then DNS failed (`lookup auth.docker.io on 127.0.0.53:53: server misbehaving`). The agent never started, so no model calls were made and nothing was billed.

**Why it was possible.** The home connection gives about 0.8 MB/s and dropped during the download. Harbor builds the image inside the trial with no retries, so one network drop loses the whole trial.

**Fix.** Pull each task's base image with `docker pull` before the trial, retrying up to 3 times. `docker pull` keeps finished layers between tries. Harbor's build then finds the image locally.

**Result.** Pending. We also moved to a faster network (about 2.6 MB/s, up from 0.8 MB/s). The rerun is `runs-tuning/smoke-B-moto-9727-r2`.

**What this means for the held-out runs.** Each task needs its own 1–2 GB image, about 20–40 minutes per task at this speed. Pull all held-out images as soon as the list arrives, before any agent runs. A, B and Best share each image, so each one downloads once.
