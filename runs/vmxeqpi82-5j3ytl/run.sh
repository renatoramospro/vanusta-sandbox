#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxeqpi82-5j3ytl====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxeqpi82-5j3ytl exit=${code}====="
exit "$code"
