#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxd81rft-yvlv0v====="
(
  set -e
  python 'simulation_pcm_scenarios.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxd81rft-yvlv0v exit=${code}====="
exit "$code"
