Open a bash or shell script and cd into the folder with all the files in it.
Run the monitor and within 3 seconds or however long you set it to be, run the auth_service. 
These can be ran by typing python or python3 [monitor.py] or auth_serivce.py
then test the auth by running the test file and seeing if it crashes or not.  
  
To try the spoofing packets, run python monitor.py in a bash terminal.  
In another bash terminal run python auth_service.py.  
In a different bash terminal run python spoofer.py.  
Go bask to the terminal running auth_service and cancel the service by pressing "ctrl" and "c".  
This will keep the monitor heartbeat alive with the spoofed packets instead of the legit ones. 
