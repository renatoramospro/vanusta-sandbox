#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxr00bg0-ombj0k====="
(
  set -e
  python 'interprocedural_optimizer.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxr00bg0-ombj0k exit=${code}====="
exit "$code"
