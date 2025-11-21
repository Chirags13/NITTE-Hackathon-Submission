"""Publisher for Google Forms. This script demonstrates how to create a Form and add questions
using the Google Forms API with a service account. See publisher/README_GOOGLE_FORMS.md for setup.
"""
import json, os, argparse
from google.oauth2 import service_account
from googleapiclient.discovery import build

SCOPES = ['https://www.googleapis.com/auth/forms.body', 'https://www.googleapis.com/auth/drive']
SERVICE_ACCOUNT_FILE = os.path.join(os.path.dirname(__file__), '..', 'creds', 'google_service_account.json')

def get_forms_service():
    creds = service_account.Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE, scopes=SCOPES)
    service = build('forms', 'v1', credentials=creds)
    return service

def create_form(title, description='Auto-generated quiz'):
    service = get_forms_service()
    body = { "info": {"title": title, "documentTitle": title, "description": description} }
    form = service.forms().create(body=body).execute()
    return form['formId']

def add_mcq(form_id, question_text, options):
    service = get_forms_service()
    opt_objs = [{"value": str(o)} for o in options]
    req = {
      "requests": [
        {
          "createItem": {
            "item": {
              "title": question_text,
              "questionItem": {
                "question": {
                  "required": True,
                  "choiceQuestion": {
                    "type": "RADIO",
                    "options": opt_objs
                  }
                }
              }
            },
            "location": {"index": 0}
          }
        }
      ]
    }
    service.forms().batchUpdate(formId=form_id, body=req).execute()

def publish_from_validated(validated_json_path, form_title):
    with open(validated_json_path) as f:
        questions = json.load(f)
    fid = create_form(form_title)
    for q in questions:
        text = q.get('story_text') or q.get('question') or 'Question'
        opts = [q['options'][k] for k in sorted(q['options'].keys())]
        add_mcq(fid, text, opts)
    print('Created form with ID:', fid)

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('validated_json')
    ap.add_argument('--title', default='Quant Quiz')
    args = ap.parse_args()
    publish_from_validated(args.validated_json, args.title)
