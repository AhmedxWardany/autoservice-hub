import os
from flask import Flask
from dotenv import load_dotenv
from routes.dashboard import dashboard_bp
from queries.dashboard_queries import get_low_stock_parts
from routes.branches import branches_bp
from routes.customers import customers_bp
from routes.vehicles import vehicles_bp
from routes.mechanics import mechanics_bp
from routes.services import services_bp
from routes.appointments import appointments_bp
from routes.service_orders import service_orders_bp
from routes.payments import payments_bp
from routes.inventory import inventory_bp
from routes.reports import reports_bp

load_dotenv()


def create_app():
    app = Flask(__name__)
    app.secret_key = (
        os.getenv("SECRET_KEY")
        or os.getenv("FLASK_SECRET_KEY")
        or "dev-secret-key-change-me"
    )
    app.register_blueprint(branches_bp)
    app.register_blueprint(customers_bp)
    app.register_blueprint(vehicles_bp)
    app.register_blueprint(mechanics_bp)
    app.register_blueprint(services_bp)
    app.register_blueprint(appointments_bp)
    app.register_blueprint(service_orders_bp)
    app.register_blueprint(payments_bp)
    app.register_blueprint(inventory_bp)
    app.register_blueprint(reports_bp)

    # Register Blueprints
    app.register_blueprint(dashboard_bp)

    # Inject low stock count globally for the Top Header notification bell
    @app.context_processor
    def inject_global_alerts():
        try:
            low_stock = get_low_stock_parts()
            return {"global_low_stock_count": len(low_stock)}
        except Exception:
            return {"global_low_stock_count": 0}

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)