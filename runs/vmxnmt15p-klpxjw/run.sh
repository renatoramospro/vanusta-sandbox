#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxnmt15p-klpxjw====="
(
  set -e
  python 'vm.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxnmt15p-klpxjw exit=${code}====="
exit "$code"
