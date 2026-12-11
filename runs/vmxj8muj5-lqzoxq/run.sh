#!/usr/bin/env bash
echo "=====VANUSTA-BEGIN-vmxj8muj5-lqzoxq====="
(
  set -e
  python 'simulation_detector.py'
) 2>&1
code=$?
echo "=====VANUSTA-END-vmxj8muj5-lqzoxq exit=${code}====="
exit "$code"
