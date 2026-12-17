#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxrhwk1z-vu9nbh====="
(
  set -e
  python 'btb_monitor.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxrhwk1z-vu9nbh exit=${code}====="
exit "$code"
