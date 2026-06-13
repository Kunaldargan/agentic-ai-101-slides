# Tasks

## Renderer

- [x] Add safe standard Markdown image rendering with captions.
- [x] Add allowlisted `bar` and `line` Chart.js blocks.
- [x] Add graceful image and chart error states.
- [x] Preserve Mermaid, code, tables, widgets, navigation, zoom, and themes.
- [x] Add safe Python serving for repository-root assets.

## Grounded Content

- [x] Render four exact reference slides from supplied PDFs.
- [x] Add source-page captions for every reference image.
- [x] Add a grounded reflection comparison chart.
- [x] Add the cited multi-agent debate comparison chart.

## Documentation

- [x] Create root `implementation_plan.md`.
- [x] Create root `tasks.md`.
- [x] Create root `agents.md` with the `$imagegen` skill link.

## Verification

- [x] Run standard-library tests.
- [x] Verify asset serving and traversal rejection.
- [x] Run Save & Apply API smoke test.
- [x] Compile and inspect root `index.html`.
- [x] Run headless Chrome smoke test.
- [x] Confirm all four reference images render and remain legible.

## GitHub Pages

- [x] Add a build-only static compilation command.
- [x] Add an official GitHub Pages Actions workflow.
- [x] Remove the broken, unnecessary reference-repository gitlink.
- [x] Skip submodule checkout during Pages deployment.
- [x] Opt Actions into Node.js 24.
- [ ] Enable **Settings → Pages → Source: GitHub Actions**.
- [ ] Push changes to `main` and confirm the deployment URL.
