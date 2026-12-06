#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxc0yu0s-s8w78k====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxc0yu0s-s8w78k exit=${code}====="
exit "$code"
