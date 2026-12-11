#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxj9pdgh-h4twax====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxj9pdgh-h4twax exit=${code}====="
exit "$code"
