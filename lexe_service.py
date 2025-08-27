import os
import subprocess
import requests
import logging
import time
import zipfile
import urllib.request
from pathlib import Path

logger = logging.getLogger(__name__)

class LexeService:
    def __init__(self):
        self.sidecar_process = None
        self.base_url = "http://localhost:5393"
        self.client_credentials = os.getenv("LEXE_CLIENT_CREDENTIALS")
        self.mock_mode = False
        
        if not self.client_credentials:
            logger.warning("LEXE_CLIENT_CREDENTIALS not found - running in mock mode")
            self.mock_mode = True
        else:
            # Clean up the credentials (remove any quotes or extra whitespace)
            self.client_credentials = self.client_credentials.strip().strip('"').strip("'").strip()
            # Fix base64 padding if needed
            import base64
            try:
                # Add padding if missing
                missing_padding = len(self.client_credentials) % 4
                if missing_padding:
                    self.client_credentials += '=' * (4 - missing_padding)
                # Validate it's proper base64
                base64.b64decode(self.client_credentials)
                logger.info("LEXE_CLIENT_CREDENTIALS validated successfully")
            except Exception as e:
                logger.error(f"Invalid LEXE_CLIENT_CREDENTIALS format: {e}")
                logger.warning("Falling back to mock mode due to invalid credentials")
                self.mock_mode = True
    
    def download_and_extract_sidecar(self):
        """Download and extract the Lexe sidecar binary"""
        sidecar_dir = Path("./bin")
        sidecar_dir.mkdir(exist_ok=True)
        
        sidecar_path = sidecar_dir / "lexe-sidecar"
        
        if sidecar_path.exists():
            logger.info("Lexe sidecar binary already exists")
            return str(sidecar_path)
        
        # Download the zip file
        zip_url = "https://github.com/lexe-app/lexe-sidecar-sdk/releases/download/lexe-sidecar-v0.2.0/lexe-sidecar-linux-x86_64.zip"
        zip_path = sidecar_dir / "lexe-sidecar.zip"
        
        logger.info(f"Downloading Lexe sidecar from {zip_url}")
        urllib.request.urlretrieve(zip_url, zip_path)
        
        # Extract the binary
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(sidecar_dir)
        
        # Make it executable
        sidecar_path.chmod(0o755)
        
        # Clean up zip file
        zip_path.unlink()
        
        logger.info(f"Lexe sidecar extracted to {sidecar_path}")
        return str(sidecar_path)
    
    def start_sidecar(self):
        """Start the Lexe sidecar as a subprocess"""
        if self.mock_mode:
            logger.warning("Running in mock mode - Lexe sidecar not started")
            return
            
        if self.sidecar_process and self.sidecar_process.poll() is None:
            logger.info("Lexe sidecar is already running")
            return
        
        sidecar_path = self.download_and_extract_sidecar()
        
        # Log credentials info for debugging (first/last few chars only)
        if self.client_credentials:
            creds_preview = f"{self.client_credentials[:20]}...{self.client_credentials[-20:]}"
            logger.info(f"Starting sidecar with credentials: {creds_preview}")
        
        logger.info("Starting Lexe sidecar process")
        try:
            # Pass credentials directly via command line argument
            # Only include credentials arg if not in mock mode
            cmd = [sidecar_path, "--listen-addr", "0.0.0.0:5393"]
            if self.client_credentials:
                cmd.extend(["--client-credentials", self.client_credentials])
            
            self.sidecar_process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            # Wait for the sidecar to be ready
            self.wait_for_sidecar_ready()
            logger.info("Lexe sidecar started successfully")
            
        except Exception as e:
            logger.error(f"Failed to start Lexe sidecar: {e}")
            raise
    
    def wait_for_sidecar_ready(self, timeout=30):
        """Wait for the sidecar to be ready to accept requests"""
        start_time = time.time()
        
        # Check for early process termination
        if self.sidecar_process.poll() is not None:
            stderr = self.sidecar_process.stderr.read()
            logger.error(f"Lexe sidecar terminated early with error: {stderr}")
            raise RuntimeError(f"Lexe sidecar failed to start: {stderr}")
        
        while time.time() - start_time < timeout:
            try:
                response = requests.get(f"{self.base_url}/v1/health", timeout=2)
                if response.status_code == 200:
                    return True
            except requests.exceptions.RequestException:
                pass
            
            # Check if process died
            if self.sidecar_process.poll() is not None:
                stderr = self.sidecar_process.stderr.read()
                logger.error(f"Lexe sidecar died: {stderr}")
                raise RuntimeError(f"Lexe sidecar terminated: {stderr}")
            
            time.sleep(1)
        
        raise RuntimeError("Lexe sidecar failed to start within timeout period")
    
    def stop_sidecar(self):
        """Stop the Lexe sidecar process"""
        if self.sidecar_process:
            self.sidecar_process.terminate()
            self.sidecar_process.wait()
            logger.info("Lexe sidecar stopped")
    
    def get_node_info(self):
        """Get node information from Lexe sidecar"""
        if self.mock_mode:
            return {
                "version": "mock",
                "balance": "0",
                "node_pk": "mock_node_public_key"
            }
        try:
            response = requests.get(f"{self.base_url}/v1/node/node_info", timeout=15)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to get node info: {e}")
            raise
    
    def create_invoice(self, amount_sats, description="Pledge2Play stake", expiration_secs=3600):
        """Create a Lightning invoice"""
        if self.mock_mode:
            # Return mock invoice for testing
            import time
            mock_index = f"mock_{int(time.time())}_{amount_sats}"
            return {
                "invoice": f"lnbc{amount_sats}mockInvoiceForTesting1234567890abcdefghijklmnopqrstuvwxyz",
                "index": mock_index,
                "amount": str(amount_sats),
                "expires_at": int(time.time() + expiration_secs) * 1000
            }
        try:
            payload = {
                "amount": str(amount_sats),
                "description": description,
                "expiration_secs": expiration_secs
            }
            
            response = requests.post(
                f"{self.base_url}/v1/node/create_invoice",
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=15
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to create invoice: {e}")
            raise
    
    def check_payment_status(self, payment_index):
        """Check the status of a payment"""
        if self.mock_mode:
            # In mock mode, simulate payment as completed after a few checks
            if "mock_" in payment_index:
                return {"status": "completed"}
            return {"status": "pending"}
        try:
            response = requests.get(
                f"{self.base_url}/v1/node/payment",
                params={"index": payment_index},
                timeout=15
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to check payment status: {e}")
            raise
    
    def pay_invoice(self, invoice):
        """Pay a Lightning invoice"""
        if self.mock_mode:
            # Return mock payment result
            import time
            return {
                "index": f"mock_payout_{int(time.time())}",
                "status": "completed"
            }
        try:
            payload = {"invoice": invoice}
            
            response = requests.post(
                f"{self.base_url}/v1/node/pay_invoice",
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=15
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to pay invoice: {e}")
            raise

# Global instance
lexe_service = LexeService()
