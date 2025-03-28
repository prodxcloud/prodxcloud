kubectl apply -f django-deployment.yaml
kubectl apply -f celery-worker-deployment.yaml
kubectl apply -f celery-beat-deployment.yaml  # Optional

kubectl logs -l app=celery-worker

kubectl exec -it celery-worker-deployment-56d5766658-xfwfk -- curl -v localhost:5555
celery-worker-deployment-56d5766658-xfwfk


helm install redis-exporter bitnami/redis-exporter --namespace monitoring --set redisAddress=redis://a85f27b1879b94c11b30ad5d1e81c83a-2092705005.us-west-2.elb.amazonaws.com:6379


helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo update

#1
helm install redis-exporter prometheus-community/prometheus-redis-exporter --namespace monitoring --create-namespace \
  --set redisAddress=redis://a85f27b1879b94c11b30ad5d1e81c83a-2092705005.us-west-2.elb.amazonaws.com:6379
# 2


kubectl exec celery-worker-deployment-56d5766658-xfwfk -- python manage.py makemigrations
kubectl exec celery-worker-deployment-56d5766658-xfwfk -- python manage.py migrate 
kubectl exec celery-worker-deployment-56d5766658-xfwfk -- python manage.py payments
kubectl exec celery-worker-deployment-56d5766658-xfwfk -- python manage.py migrate accounts 0005 --fake

kubectl exec celery-worker-deployment-56d5766658-xfwfk -- python manage.py showmigrations celery_beat
