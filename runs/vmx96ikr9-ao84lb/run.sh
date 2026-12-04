#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx96ikr9-ao84lb====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx96ikr9-ao84lb exit=${code}====="
exit "$code"
