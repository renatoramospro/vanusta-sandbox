#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx27wfyq-wuh7wc====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx27wfyq-wuh7wc exit=${code}====="
exit "$code"
