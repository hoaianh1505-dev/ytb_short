"""Allow running the pipeline with `python -m ytb_flow`."""

from .cli import main

if __name__ == "__main__":
    raise SystemExit(main())
