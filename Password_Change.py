import json
  import urllib.request

  API_ENDPOINT = 'https://109a7a87.portswigger.cloud/graphql/v1'
  API_KEY = 'YOUR_API_KEY_HERE'

  # Step 1: Fetch the TOTP recorded login from site 96
  fetch_query = '{ site(id: "96") { application_logins { recorded_logins { id label script authenticationStatusCheck { url confirmationText } } } } }'

  payload = json.dumps({"query": fetch_query}).encode('utf-8')
  req = urllib.request.Request(API_ENDPOINT, data=payload, headers={'Content-Type': 'application/json', 'Authorization': API_KEY})
  with urllib.request.urlopen(req) as response:
      site_data = json.loads(response.read().decode('utf-8'))

  recorded_logins = site_data['data']['site']['application_logins']['recorded_logins']
  totp_login = next((l for l in recorded_logins if l['label'] == 'TOTP'), None)

  # Step 2: Update the password typedValue in the script
  script = json.loads(totp_login['script'])
  for event in script:
      if event.get('eventType') == 'typing' and event.get('id') == 'password':
          event['typedValue'] = 'TEST123'

  # Step 3: Push the update back
  mutation = """
  mutation UpdateRecordedLogin($input: UpdateSiteRecordedLoginInput!) {
      update_site_recorded_login(input: $input) {
          recorded_login {
              id
              label
          }
      }
  }
  """

  variables = {
      "input": {
          "id": totp_login['id'],
          "recorded_login": {
              "label": totp_login['label'],
              "script": json.dumps(script, indent=4)
          }
      }
  }

  payload = json.dumps({"query": mutation, "variables": variables}).encode('utf-8')
  req = urllib.request.Request(API_ENDPOINT, data=payload, headers={'Content-Type': 'application/json', 'Authorization': API_KEY})
  with urllib.request.urlopen(req) as response:
      result = json.loads(response.read().decode('utf-8'))
      print(json.dumps(result, indent=2))