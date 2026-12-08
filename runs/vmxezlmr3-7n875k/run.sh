#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxezlmr3-7n875k====="
(
  set -e
  python -m pip install -q --disable-pip-version-check 'numpy'
  python 'detector.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxezlmr3-7n875k exit=${code}====="
exit "$code"
