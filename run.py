from waitress import serve
from multitenantsaas.wsgi import application

if __name__ == '__main__':
    print("Starting Django backend server on http://127.0.0.1:8585")
    serve(application, host='127.0.0.1', port=8585) 