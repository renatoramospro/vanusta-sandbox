#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx8zbt20-8jdc5m====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx8zbt20-8jdc5m exit=${code}====="
exit "$code"
