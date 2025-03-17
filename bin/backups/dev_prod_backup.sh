#!/bin/bash

# License: MIT
# Author: Joel Wembo
# Company: prodxcloud LLC
# Copyright (c) 2024 prodxcloud LLC. All rights reserved.

# Copyright (c) 2024 ProdxCloud. All rights reserved.
# This software is proprietary and confidential.
# Unauthorized copying of this file, via any medium is strictly prohibited.

# This script uses Kubernetes and AWS CLI to perform several actions for managing PostgreSQL databases 
# and backing them up. Here's an explanation of each section:
# Set the name of a single PostgreSQL pod
export SINGLE_POD_NAME=$(kubectl get pod -l app=postgres -o jsonpath="{.items[0].metadata.name}")

# Wait until the pod is ready
kubectl wait --for=condition=Ready pod/$SINGLE_POD_NAME --timeout=60s

# Describe the pod and retrieve logs
kubectl describe pod $SINGLE_POD_NAME
kubectl logs $SINGLE_POD_NAME

# Function to check if a database exists and create if it doesn't
check_or_create_db() {
  local db_name=$1
  kubectl exec $SINGLE_POD_NAME -- psql -U postgres -d postgres -tc "SELECT 1 FROM pg_database WHERE datname = '${db_name}';" | grep -q 1 || \
  kubectl exec $SINGLE_POD_NAME -- psql -U postgres -d postgres -c "CREATE DATABASE ${db_name};"
}

# Check and create necessary databases if they don't exist
check_or_create_db "stagingmain"
check_or_create_db "devmain"

# Perform database backups
kubectl exec -i $SINGLE_POD_NAME -- pg_dump -U postgres -h localhost -d stagingmain -F c -b -v > stagingmain_backup.dump
kubectl exec -i $SINGLE_POD_NAME -- pg_dump -U postgres -h localhost -d devmain -F c -b -v > devmain_backup.dump

# Get the current date and time in YYYY-MM-DD_HH-MM-SS format
TIMESTAMP=$(date +%Y-%m-%d_%H-%M-%S)

# Create a timestamped folder in S3 and upload the files
aws s3 cp stagingmain_backup.dump s3://db-brain/$TIMESTAMP/stagingmain_backup.dump
aws s3 cp devmain_backup.dump s3://db-brain/$TIMESTAMP/devmain_backup.dump
