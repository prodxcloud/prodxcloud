#!/bin/bash

# License: MIT
# Author: Joel Wembo
# Company: prodxcloud LLC
# Copyright (c) 2024 prodxcloud LLC. All rights reserved.

# Copyright (c) 2024 ProdxCloud. All rights reserved.
# This software is proprietary and confidential.
# Unauthorized copying of this file, via any medium is strictly prohibited.

# Download the latest folder from an S3 bucket containing database backups

# If dos2unix is not available, you can remove carriage returns using sed:
# sed -i 's/\r$//' pull_backups_folders.sh

# Get the current date and time in YYYY-MM-DD_HH-MM-SS format
TIMESTAMP=$(date +%Y-%m-%d_%H-%M-%S)

# Fetch the latest folder name by listing objects and sorting by last modified timestamp
LATEST_FOLDER=$(aws s3 ls s3://db-brain/ --recursive | sort | tail -n 1 | awk '{print $4}' | cut -d'/' -f1)

# Sync only the latest folder from S3 to the local directory
if [ -n "$LATEST_FOLDER" ]; then
    echo "Syncing the latest folder: $LATEST_FOLDER"
    aws s3 sync s3://db-brain/$LATEST_FOLDER ./dbbackups/$LATEST_FOLDER
else
    echo "No folders found in the S3 bucket."
fi
