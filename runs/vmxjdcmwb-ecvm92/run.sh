#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxjdcmwb-ecvm92====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxjdcmwb-ecvm92 exit=${code}====="
exit "$code"
