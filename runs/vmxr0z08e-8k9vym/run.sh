#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxr0z08e-8k9vym====="
(
  set -e
  python 'run.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxr0z08e-8k9vym exit=${code}====="
exit "$code"
