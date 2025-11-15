# firestore_client.py
import os
from google.cloud import firestore
from firebase_admin import credentials, initialize_app
from google.auth.exceptions import DefaultCredentialsError

def get_firestore_client():
    # Initialize firebase-admin once to pick up GOOGLE_APPLICATION_CREDENTIALS
    try:
        cred_path = os.environ.get("GOOGLE_APPLICATION_CREDENTIALS")
        if cred_path:
            cred = credentials.Certificate(cred_path)
            try:
                initialize_app(cred)
            except Exception:
                # already initialized
                pass
        else:
            try:
                initialize_app()
            except Exception:
                pass
    except DefaultCredentialsError:
        pass
    client = firestore.Client()
    return client
