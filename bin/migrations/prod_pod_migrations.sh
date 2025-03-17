#!/bin/bash

# Get the name of the first pod matching the label
SINGLE_POD_NAME=$(kubectl get pod -l app=django-deployment-staging -o jsonpath="{.items[0].metadata.name}")
# Wait for the pod to be in a Ready state
kubectl wait --for=condition=Ready pod/$SINGLE_POD_NAME --timeout=3600s || true

# Log pod information
kubectl logs $SINGLE_POD_NAME || true
kubectl describe pod $SINGLE_POD_NAME || true

# Execute commands within the pod
# kubectl exec --namespace=default $SINGLE_POD_NAME -- /bin/bash -c "
#     mkdir -p /backend/fixtures/recommender/ && \
#     if [ ! -f /backend/fixtures/recommender/rating_complete.csv ]; then
#         curl -O https://ai-contents-media.s3.us-west-2.amazonaws.com/data/rating_complete.csv && mv rating_complete.csv /backend/fixtures/recommender/;
#     else
#         echo 'rating_complete.csv already exists, skipping download.';
#     fi && \
#     if [ ! -f /backend/fixtures/recommender/pre_merged_anime.csv ]; then
#         curl -O https://ai-contents-media.s3.us-west-2.amazonaws.com/data/pre_merged_anime.csv && mv pre_merged_anime.csv /backend/fixtures/recommender/;
#     else
#         echo 'pre_merged_anime.csv already exists, skipping download.';
#     fi && \
#     if [ ! -f /backend/fixtures/recommender/watching_status.csv ]; then
#         curl -O https://ai-contents-media.s3.us-west-2.amazonaws.com/data/watching_status.csv && mv watching_status.csv /backend/fixtures/recommender/;
#     else
#         echo 'watching_status.csv already exists, skipping download.';
#     fi
# "
# Run Django management commands
kubectl exec --namespace=default $SINGLE_POD_NAME -- python manage.py makemigrations || true
kubectl exec --namespace=default $SINGLE_POD_NAME -- python manage.py migrate || true
kubectl exec --namespace=default $SINGLE_POD_NAME -- python manage.py create_default_superuser || true
kubectl exec --namespace=default $SINGLE_POD_NAME -- python manage.py loaddata fixtures/initial-dev.json -e contenttypes || true
kubectl exec --namespace=default $SINGLE_POD_NAME -- python manage.py loaddata fixtures/spotify-tracks-dataset.json -e contenttypes || true
kubectl exec --namespace=default $SINGLE_POD_NAME -- python manage.py loaddata fixtures/spotify-recommendation-dataset.json -e contenttypes || true
kubectl exec --namespace=default $SINGLE_POD_NAME -- python manage.py loaddata fixtures/tmdb-movies-dataset.json -e contenttypes || true
kubectl exec --namespace=default $SINGLE_POD_NAME -- python manage.py send_email || true
# Log pod information again at the end
kubectl logs $SINGLE_POD_NAME || true
