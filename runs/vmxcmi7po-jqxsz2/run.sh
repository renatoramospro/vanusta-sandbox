#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxcmi7po-jqxsz2====="
(
  set -e
  python 'simulation.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxcmi7po-jqxsz2 exit=${code}====="
exit "$code"
