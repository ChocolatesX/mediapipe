# AGENTS.md

## Cursor Cloud specific instructions

This repository is **MediaPipe**, a Bazel-driven, multi-language (C++ / Python / TypeScript / Java / ObjC) on-device ML framework. It is a build-from-source library/SDK, **not** a client–server app: there are no databases, web servers, or `docker-compose` services to start. "Running the app" means building and running a Bazel target; "testing end to end" means running Bazel test targets.

### Toolchain (already provisioned on the VM snapshot)
- `bazel` is `bazelisk` on `PATH`; it auto-selects the version pinned in `.bazelversion` (currently `7.4.1`). No need to install Bazel.
- System build deps are preinstalled: `build-essential`, `clang`, OpenCV dev libs (`libopencv-*-dev`, `python3-opencv` → OpenCV 4.6), `ffmpeg`, and Mesa GL/EGL dev libs.
- Python project deps come from `requirements.txt`; JS dev deps from `package.json` (pnpm). The startup update script refreshes both.

### Build / run / test (CPU-only)
- This VM has **no GPU**. ALWAYS pass `--define MEDIAPIPE_DISABLE_GPU=1` to every `bazel build`/`bazel run`/`bazel test` command, otherwise GL/EGL targets fail to link.
- Canonical "hello world" (exercises the core graph engine):
  - `GLOG_logtostderr=1 bazel run --define MEDIAPIPE_DISABLE_GPU=1 mediapipe/examples/desktop/hello_world:hello_world` → prints `Hello World!` 10 times.
- Example framework tests: `bazel test --define MEDIAPIPE_DISABLE_GPU=1 //mediapipe/framework:packet_test //mediapipe/framework:collection_test`.
- List test targets with e.g. `bazel query 'kind("cc_test", //mediapipe/framework/...)'`.

### Gotchas
- The **first** Bazel build is slow (~5 min on 4 CPUs) because it fetches+compiles protobuf/abseil/TensorFlow deps. Subsequent builds are incremental and fast. Do not assume a long-running build is hung.
- `bazel` writes `MODULE.bazel.lock` (untracked) at the repo root — leave it; it is not committed.
- `pnpm install` reports the lockfile is slightly out of date vs `package.json`; this is a pre-existing repo state. Use plain `pnpm install` (not `--frozen-lockfile`). Do not commit the resulting `pnpm-lock.yaml` churn unless intentionally updating deps.
- There is no repo-wide lint command. C++ uses `clang-format`; the web/TS package uses `typescript` (`tsc`) via Bazel.
- OpenCV-dependent targets (most desktop vision examples) require `third_party/opencv_linux.BUILD` to be edited for OpenCV 4 header paths per `docs/getting_started/install.md`; the `hello_world` example does not use OpenCV and needs no such change.
- The Python wheel and Web/Android/iOS products all build on the same Bazel core and are heavier to build; treat them as optional and build only the specific target you need.
