"""scan: look for secrets in kept traces."""
import os
import sys

from ..errors import UsageError, die
from ..secret_scan import report_secrets


def scan(args):
    if len(args) != 1 or args[0].startswith("-"):
        raise UsageError
    if not os.path.exists(args[0]):
        die("scan", f"no such file or directory: {args[0]}")
    n = report_secrets("scan", [os.path.abspath(args[0])])
    if n != 0:
        sys.exit(1)
    print(f"ab-test-instructions scan: no secret found in {args[0]}")
