#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxjcphsn-j5zf30====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxjcphsn-j5zf30 exit=${code}====="
exit "$code"
