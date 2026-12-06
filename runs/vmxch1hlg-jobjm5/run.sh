#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxch1hlg-jobjm5====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxch1hlg-jobjm5 exit=${code}====="
exit "$code"
