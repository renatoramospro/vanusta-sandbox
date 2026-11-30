#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx33gsof-2ufqf8====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx33gsof-2ufqf8 exit=${code}====="
exit "$code"
