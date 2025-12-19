import subprocess
import threading
import time
import requests
import os
import signal
from typing import Dict, Optional
import sys

class StreamlitRunner:
    def __init__(self):
        self.processes: Dict[str, subprocess.Popen] = {}
        self.ports: Dict[str, int] = {
            'injury_risk': 8501,
            'mind_muscle': 8502,
            'recovery_score': 8503,
            'emotional_eating': 8504,
            'neuro_trainer': 8505
        }
    
    def is_port_in_use(self, port: int) -> bool:
        """Check if a port is already in use"""
        try:
            response = requests.get(f'http://localhost:{port}', timeout=2)
            return True
        except:
            return False
    
    def start_app(self, app_name: str) -> bool:
        """Start a Streamlit app if not already running"""
        # Check if process is already running and healthy
        if app_name in self.processes:
            process = self.processes[app_name]
            if process.poll() is None:  # Process is still running
                port = self.ports.get(app_name)
                if self.is_port_in_use(port):
                    print(f"{app_name} is already running on port {port}")
                    return True
        
        port = self.ports.get(app_name)
        if not port:
            print(f"No port configured for {app_name}")
            return False
        
        app_path = f"streamlit_apps/{app_name}/app.py"
        if not os.path.exists(app_path):
            print(f"App file not found: {app_path}")
            return False
        
        try:
            # Kill any existing process on this port
            if self.is_port_in_use(port):
                print(f"Port {port} is in use, attempting to free it...")
                self.stop_app(app_name)
                time.sleep(2)
            
            # Get the python executable (important for virtual environments)
            python_exe = sys.executable
            
            # Start Streamlit process
            cmd = [
                python_exe, '-m', 'streamlit', 'run', app_path,
                '--server.port', str(port),
                '--server.headless', 'true',
                '--browser.gatherUsageStats', 'false',
                '--server.address', 'localhost'
            ]
            
            print(f"Starting {app_name} with command: {' '.join(cmd)}")
            
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                cwd=os.getcwd()
            )
            
            self.processes[app_name] = process
            
            # Wait for app to start (with more detailed feedback)
            print(f"Waiting for {app_name} to start on port {port}...")
            for attempt in range(30):  # Wait up to 30 seconds
                if process.poll() is not None:
                    # Process died
                    stdout, stderr = process.communicate()
                    print(f"Process died: stdout={stdout.decode()}, stderr={stderr.decode()}")
                    return False
                
                try:
                    response = requests.get(f'http://localhost:{port}', timeout=1)
                    if response.status_code == 200:
                        print(f"{app_name} started successfully on port {port}")
                        return True
                except:
                    pass
                
                if attempt % 5 == 0 and attempt > 0:
                    print(f"Still waiting... (attempt {attempt+1}/30)")
                time.sleep(1)
            
            print(f"Timeout waiting for {app_name} to start. Check if Streamlit is installed.")
            self.stop_app(app_name)
            return False
            
        except Exception as e:
            print(f"Error starting {app_name}: {e}")
            return False
    
    def stop_app(self, app_name: str):
        """Stop a Streamlit app"""
        if app_name in self.processes:
            process = self.processes[app_name]
            if process.poll() is None:
                print(f"Stopping {app_name}...")
                process.terminate()
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    print(f"Force killing {app_name}...")
                    process.kill()
                    # Force cleanup on Windows
                    try:
                        process.kill()
                    except:
                        pass
            del self.processes[app_name]
    
    def stop_all(self):
        """Stop all running Streamlit apps"""
        print("Stopping all Streamlit apps...")
        for app_name in list(self.processes.keys()):
            self.stop_app(app_name)
    
    def get_app_url(self, app_name: str) -> Optional[str]:
        """Get the URL for a running app"""
        port = self.ports.get(app_name)
        if port and app_name in self.processes:
            return f'http://localhost:{port}'
        return None
    
    def get_status(self) -> dict:
        """Get status of all apps"""
        status = {}
        for app_name, port in self.ports.items():
            if app_name in self.processes:
                process = self.processes[app_name]
                is_alive = process.poll() is None
                is_responding = self.is_port_in_use(port) if is_alive else False
                status[app_name] = {
                    'running': is_alive,
                    'responding': is_responding,
                    'port': port,
                    'url': f'http://localhost:{port}' if is_responding else None
                }
            else:
                status[app_name] = {
                    'running': False,
                    'responding': False,
                    'port': port,
                    'url': None
                }
        return status

# Global instance
streamlit_runner = StreamlitRunner()