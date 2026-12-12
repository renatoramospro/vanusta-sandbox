#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxl0i65o-s923em====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxl0i65o-s923em exit=${code}====="
exit "$code"
