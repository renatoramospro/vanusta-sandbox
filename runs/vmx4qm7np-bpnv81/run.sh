#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmx4qm7np-bpnv81====="
(
  set -e
  python 'mock_server.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmx4qm7np-bpnv81 exit=${code}====="
exit "$code"
