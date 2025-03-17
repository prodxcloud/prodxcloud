#!/bin/bash

# sed -i 's/\r$//'  ./dev_restore.sh
# Restore the latest production or dev database backups in a Kubernetes pod

# Get the current date and time in YYYY-MM-DD_HH-MM-SS format
TIMESTAMP=$(date +%Y-%m-%d_%H-%M-%S)

# Get the latest folder name by listing objects in the S3 bucket and finding the latest folder
LATEST_FOLDER=$(aws s3 ls s3://db-brain/ --recursive | sort | tail -n 1 | awk '{print $4}' | cut -d'/' -f1)

# Check if the latest folder was found
if [ -z "$LATEST_FOLDER" ]; then
    echo "No backup folder found in the S3 bucket."
    exit 1
fi

echo "Latest folder found: $LATEST_FOLDER"

# Define paths for the backup files
dev_BACKUP_PATH="s3://db-brain/$LATEST_FOLDER/devmain_backup.dump"

# Download the backup files
echo "Downloading dev backup..."
aws s3 cp $dev_BACKUP_PATH ./devmain_backup.dump

# Get the name of the pod for database restoration
SINGLE_POD_NAME=$(kubectl get pods -l app=postgres -o jsonpath="{.items[0].metadata.name}")

# No need to wait if the pod is already running
# kubectl wait --for=condition=Ready pod/$SINGLE_POD_NAME --timeout=10s

# Check if the pod name was found
if [ -z "$SINGLE_POD_NAME" ]; then
    echo "No Kubernetes pod found with the specified label."
    exit 1
fi

# Restore the backups in Kubernetes
echo "Restoring dev database..."
kubectl exec -i $SINGLE_POD_NAME -- /usr/local/bin/pg_restore -U postgres -h localhost -d devmain -v < ./devmain_backup.dump

echo "Restore process completed."

kubectl logs $SINGLE_POD_NAME