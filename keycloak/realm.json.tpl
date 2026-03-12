{
  "realm": "{{KEYCLOAK_REALM}}",
  "enabled": true,
  "clients": [
    {
      "clientId": "{{KEYCLOAK_CLIENT_ID}}",
      "enabled": true,
      "publicClient": true,
      "directAccessGrantsEnabled": true,
      "standardFlowEnabled": false
    }
  ],
  "users": [
    {
      "username": "{{TEST_USER}}",
      "enabled": true,
      "credentials": [
        {
          "type": "password",
          "value": "{{TEST_USER_PASSWORD}}",
          "temporary": false
        }
      ]
    }
  ]
}
