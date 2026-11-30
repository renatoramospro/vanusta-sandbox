#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx3djb2m-8ees9h====="
(
  set -e
  python 'runtime_monitor.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx3djb2m-8ees9h exit=${code}====="
exit "$code"
