#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxpcun5z-sni0c2====="
(
  set -e
  python 'vm.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxpcun5z-sni0c2 exit=${code}====="
exit "$code"
