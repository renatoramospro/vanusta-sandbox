#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2wv6p3-jubppv====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2wv6p3-jubppv exit=${code}====="
exit "$code"
