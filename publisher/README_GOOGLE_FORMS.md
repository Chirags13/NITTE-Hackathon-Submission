Google Forms Publisher Setup
---------------------------
1. In Google Cloud Console create a project and enable the Google Forms API and Drive API.
2. Create a service account and grant it the roles: 'Forms Editor' or appropriate scopes; download JSON key.
3. Place the JSON key at: creds/google_service_account.json
4. Share a Drive folder with the service account email if you need arranged storage.
5. Run the publisher:
   python publisher/google_forms_publisher.py data/validated_questions.json --title 'HydraHacks Quiz'
