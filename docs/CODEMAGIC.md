# Codemagic setup for the Stray iOS shims

GitHub's macOS runners are capacity-starved, so Codemagic builds the shims instead.
The repo already contains `codemagic.yaml` with the workflow **Stray iOS shims**,
which runs `scripts/compile_shims.sh` and uploads `build/shims/*.dylib` as artifacts.

## One-time setup (needs your account)

1. Go to <https://codemagic.io/signup> and sign up with your GitHub account
   (`onlyforhpvictus-prog`).
2. In Codemagic, **Add application** -> choose **GitHub** -> select
   `onlyforhpvictus-prog/stray-ios`.
3. When asked for the build configuration, choose **codemagic.yaml**
   (Codemagic detects it in the repo root).
4. Open the app -> **Start new build** -> branch `main` -> workflow **Stray iOS shims** -> **Start build**.
5. When the build finishes, open the **Artifacts** section and download the shim dylibs.

## Optional: let the agent trigger builds

Create a token under **Teams -> Personal team -> API access** (or the Codemagic UI
docs page for API tokens), then set it in this session:

```powershell
$env:CODEMAGIC_API_TOKEN = '<token>'
```

With the token I can trigger builds and fetch artifacts through the Codemagic
REST API instead of you clicking through the UI.

## What we expect from the build

Five dylibs from `compile_shims.sh`:

```
libShim_AppKit.dylib
libShim_CoreGraphics.dylib
libShim_IOKit.dylib
libShim_Metal.dylib
libShim_libSystem.dylib
```

Once we have them, the remaining work is on this PC: convert the arm64 Stray.app
bundle, place the shims, package the IPA, then sign/install with Sideloadly.

## Notes

- `mac_mini_m2` is the machine type available without billing.
- The build does not need the game files - it only compiles the shims from source.
- Keep the game files out of Codemagic and GitHub.
