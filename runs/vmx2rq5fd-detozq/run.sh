#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx2rq5fd-detozq====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx2rq5fd-detozq exit=${code}====="
exit "$code"
