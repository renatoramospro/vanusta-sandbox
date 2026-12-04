#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx98rnn3-k9g26x====="
(
  set -e
  python -m pip install -q --disable-pip-version-check pytest
  python -m pytest -q
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx98rnn3-k9g26x exit=${code}====="
exit "$code"
