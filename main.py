from startup import initialize_services
from app import app

if __name__ == '__main__':
    # Initialize services before starting the app
    initialize_services()
    
    # Start the Flask application
    app.run(host='0.0.0.0', port=5000, debug=True)
