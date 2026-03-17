  import json
  import urllib.request

  API_ENDPOINT = 'https://109a7a87.portswigger.cloud/graphql/v1'
  API_KEY = 'YOUR_API_KEY_HERE'

  # Step 1: Fetch the recorded login(s) from source site
  fetch_query = '{ site(id: "243") { id name application_logins { recorded_logins { id label script authenticationStatusCheck { url confirmationText } } } } }'

  payload = json.dumps({"query": fetch_query}).encode('utf-8')
  req = urllib.request.Request(API_ENDPOINT, data=payload, headers={'Content-Type': 'application/json', 'Authorization': API_KEY})
  with urllib.request.urlopen(req) as response:
      site_data = json.loads(response.read().decode('utf-8'))

  recorded_logins = site_data['data']['site']['application_logins']['recorded_logins']

  # Step 2: Copy each recorded login to the target site
  mutation = """
  mutation CreateRecordedLogin($input: CreateSiteRecordedLoginInput!) {
      create_site_recorded_login(input: $input) {
          recorded_login {
              id
              label
          }
      }
  }
  """

  for login in recorded_logins:
      recorded_login_input = {
          "label": login["label"],
          "script": login["script"]
      }
      if login.get("authenticationStatusCheck"):
          recorded_login_input["authenticationStatusCheck"] = login["authenticationStatusCheck"]

      variables = {
          "input": {
              "site_id": "96",
              "recorded_login": recorded_login_input
          }
      }

      payload = json.dumps({"query": mutation, "variables": variables}).encode('utf-8')
      req = urllib.request.Request(API_ENDPOINT, data=payload, headers={'Content-Type': 'application/json', 'Authorization': API_KEY})
      with urllib.request.urlopen(req) as response:
          result = json.loads(response.read().decode('utf-8'))
          print(json.dumps(result, indent=2))
