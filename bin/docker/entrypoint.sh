docker build -t joelwembo/prodxcloud-backend-django .
docker tag joelwembo/prodxcloud-backend-django joelwembo/prodxcloud-backend-django:latest
docker push joelwembo/prodxcloud-backend-django:latest
docker run -p 8585:8585 joelwembo/prodxcloud-backend-django:latest

docker run -p 8585:8585 -v $(pwd)/appdata:/appdata joelwembo/prodxcloud-backend-django:latest
