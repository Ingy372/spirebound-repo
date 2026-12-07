# Hand touch-ups

`<name>.json` holds the hand edits made with the pixel workbench on that sprite (`art/workbench/README.md`).
They are our own work and live in git; `art/pipeline/render.sh` puts them back after every render
(`bench.py apply`), and reports any that no longer fit instead of applying them blind. Never edit these by hand:
use `bench.py edit`, `undo` and `palette add`.
