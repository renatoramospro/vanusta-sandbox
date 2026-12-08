#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxex8s37-jcwoo7====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxex8s37-jcwoo7 exit=${code}====="
exit "$code"
