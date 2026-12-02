#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx5hb1f6-sow4vw====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx5hb1f6-sow4vw exit=${code}====="
exit "$code"
