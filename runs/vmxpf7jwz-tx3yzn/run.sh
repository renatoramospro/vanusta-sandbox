#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxpf7jwz-tx3yzn====="
(
  set -e
  python 'instrumentation.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxpf7jwz-tx3yzn exit=${code}====="
exit "$code"
