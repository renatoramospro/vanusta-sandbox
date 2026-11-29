#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx26k9q4-rbtyok====="
(
  set -e
  python 'raft_simulation.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx26k9q4-rbtyok exit=${code}====="
exit "$code"
