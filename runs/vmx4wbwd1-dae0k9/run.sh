#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4wbwd1-dae0k9====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4wbwd1-dae0k9 exit=${code}====="
exit "$code"
