#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxpmtftk-z99rw7====="
(
  set -e
  python 'deopt_engine.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxpmtftk-z99rw7 exit=${code}====="
exit "$code"
