"""``python -m jqi``: runs the command runner directly. The ``jq`` launcher is the supported entry."""

import sys

from jqi.cli import main

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
