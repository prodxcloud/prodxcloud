docker build -t prodxcloud-backend-django .
docker tag prodxcloud-backend-django:latest joelwembo/prodxcloud-backend-django:latest
docker push joelwembo/prodxcloud-backend-django:latest
docker run -p 8585:8585 -v $(pwd)/appdata:/appdata prodxcloud-backend-django
