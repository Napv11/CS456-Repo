# Secure Session App

## How to run

You need Python 3 installed.

1. Open a terminal in this folder.
2. Create and turn on a virtual environment:

   **Mac / Linux**
   ```
   python3 -m venv venv
   source venv/bin/activate
   ```

   **Windows**
   ```
   python -m venv venv
   venv\Scripts\activate
   ```

3. Install the requirements:
   ```
   pip install -r requirements.txt
   ```

4. Start the app:
   ```
   python app.py
   ```

5. Open http://localhost:8000 in your browser.

## Test accounts

| Username | Password  | Role  |
|----------|-----------|-------|
| user1    | password1 | user  |
| user2    | password2 | user  |
| admin    | adminpass | admin |