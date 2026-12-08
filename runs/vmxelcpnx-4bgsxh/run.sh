#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxelcpnx-4bgsxh====="
(
  set -e
  python 'gateway_logic.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxelcpnx-4bgsxh exit=${code}====="
exit "$code"
