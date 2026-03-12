#!/bin/sh
set -e

sed \
  -e "s|{{KEYCLOAK_REALM}}|${KEYCLOAK_REALM}|g" \
  -e "s|{{KEYCLOAK_CLIENT_ID}}|${KEYCLOAK_CLIENT_ID}|g" \
  -e "s|{{TEST_USER}}|${TEST_USER}|g" \
  -e "s|{{TEST_USER_PASSWORD}}|${TEST_USER_PASSWORD}|g" \
  /opt/keycloak/data/import/realm.json.tpl > /opt/keycloak/data/import/realm.json

exec /opt/keycloak/bin/kc.sh start-dev --import-realm
