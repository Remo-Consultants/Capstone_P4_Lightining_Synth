#!/usr/bin/env python3
"""
Binary entrypoint: invokes lightning_synth.cli.main for generation.
Run via: poetry run lightning-synth generate ...
"""
import sys
from lightning_synth.cli import main

if __name__ == "__main__":
    sys.exit(main())
