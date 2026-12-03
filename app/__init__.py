from .app import create_app
from .env_variables import host, port, is_dev


app = create_app({"init_services": True})

if __name__ == "__main__":
    app.run(host=host, port=port, debug=is_dev)
