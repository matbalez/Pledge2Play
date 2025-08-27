"""
Startup initialization for Pledge2Play application.
Handles Lexe sidecar initialization and other startup tasks.
"""

import logging
import atexit
from lexe_service import lexe_service

logger = logging.getLogger(__name__)

def initialize_services():
    """Initialize all required services for the application"""
    logger.info("Starting Pledge2Play application initialization...")
    
    try:
        # Initialize Lexe sidecar service
        logger.info("Initializing Lexe sidecar service...")
        lexe_service.start_sidecar()
        
        # Register cleanup function for graceful shutdown
        atexit.register(cleanup_services)
        
        logger.info("Pledge2Play initialization completed successfully")
        
    except Exception as e:
        logger.error(f"Failed to initialize Pledge2Play services: {e}")
        raise

def cleanup_services():
    """Clean up services on application shutdown"""
    logger.info("Cleaning up Pledge2Play services...")
    
    try:
        # Stop Lexe sidecar process
        lexe_service.stop_sidecar()
        logger.info("Lexe sidecar stopped")
        
    except Exception as e:
        logger.error(f"Error during service cleanup: {e}")
    
    logger.info("Pledge2Play cleanup completed")

if __name__ == "__main__":
    # Can be run standalone for testing initialization
    initialize_services()
    print("Initialization test completed successfully")
