List of what each person did for MP1

Filiberto Talavera Gonzalez:  
All imports and variables with def autheticate, def handle_request, and def main() in auth_service.py  
All imports and variables with def timestamp and def main() in monitor.py.  
Provided instructions on how to test the heartbeat function through one's terminal in readme.md  

Brady Langerman:  
Implemented def timestamp and def heartbeat in auth_service.py  
Implemented incident.log to print out any crashes form the system (def log_incident) in monitor.py.  
Implemented all imports, variables, and functions in spoofer.py.  
  
Salvador Silva Oliveros:  
Video demo  
Implemented starting frame of code  
All imports, variables and functions in test_auth.py  
Provided instructions on how to test the spoof packets on the server.  


List of what each person did for MP2

Filiberto Talavera Gonzalez: 
Implemented def log_event and error handling in auth_service.py
Implemented HMAC-signing (def get_secret_key, def calculate_signature, def validate_state) in checkpoint.py
All imports, variables, and functions in auditor.py and auditor2.py
Video demo

Brady Langerman:
Moved backup and checkpoint code into backup.py and checkpoint.py
Implemented the memory request in def handle_request in auth_service.py
Updated test_auth.py to loop and print the memory after failover
Created the architectural diagram for the PDF

Salvador Silva Oliveros:
Implemented def run_primary and def run_backup in auth_service.py
Implemented def load_checkpoint and def save_checkpoint for checkpoint.json
Updated monitor.py to send ACTIVATE to the backup on heartbeat timeout
Provided instructions on how to run primary and backup in readme.md