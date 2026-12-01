#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx54h3fo-e8jsu8====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx54h3fo-e8jsu8 exit=${code}====="
exit "$code"
