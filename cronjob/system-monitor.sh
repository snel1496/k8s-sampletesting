#!/bin/bash

{
  echo "System Information"
  echo "------------------"
  echo "User: $(whoami)"
  echo "Runtime: $(hostname)"
  echo "------------------"
  echo "Job RunTime: $(date)"
  echo "------------------"
  echo "Kubernetes Information"
  echo "------------------"
  echo "kubectl version: $(kubectl version)"
  echo "kubectl cluster-info: $(kubectl cluster-info)"
  echo "------------------"
} > /data/output/file.txt 2>&1

cat /data/output/file.txt