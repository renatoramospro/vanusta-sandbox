#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxa4hkgo-dwn8gp====="
(
  set -e
  python 'simulation.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxa4hkgo-dwn8gp exit=${code}====="
exit "$code"
