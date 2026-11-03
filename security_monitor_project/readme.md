Open a bash or shell script and cd into the folder with all the files in it.
Run "python monitor.py" and within 3 seconds run "auth_service.py primary" in a seperate terminal.
In another separate terminal, run "auth_service backup".
These may have to be run with python3 for [monitor.py] or auth_serivce.py
then test the auth by running the test file "test_auth.py" in another terminal and seeing if it crashes or not.  
  
To try the spoofing packets, run python monitor.py in a bash terminal.  
In another bash terminal run python auth_service.py.  
In a different bash terminal run python spoofer.py.  
Go bask to the terminal running auth_service and cancel the service by pressing "ctrl" and "c".  
This will keep the monitor heartbeat alive with the spoofed packets instead of the legit ones. 
