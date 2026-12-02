#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx5hg2cc-hi16hg====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx5hg2cc-hi16hg exit=${code}====="
exit "$code"
