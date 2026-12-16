#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxqs2ulo-idjkbw====="
(
  set -e
  python 'profiler_logic.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxqs2ulo-idjkbw exit=${code}====="
exit "$code"
