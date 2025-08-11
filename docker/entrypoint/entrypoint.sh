#!/bin/bash
set -eo pipefail

ENV_APP_NAME="${APP_NAME}"

. ${PRIVACERA_HOME}/scripts/app-env-custom.sh
. ${PRIVACERA_HOME}/scripts/*-env-custom.sh

if [ -d "${PRIVACERA_HOME}/cust-conf" ]; then
  for env_file in "${PRIVACERA_HOME}/cust-conf"/*-env-custom.sh; do
    if [ -f "$env_file" ]; then
      . "$env_file"
    else
      echo "Warning: File '$env_file' does not exist or is not a regular file."
    fi
  done
fi

if [ "$ENABLE_DEBUG_LOGS_FOR_SCRIPT" = "true" ]; then
    set -x
fi

if [ "${ENV_APP_NAME}" != "${APP_NAME}" ]; then
    echo "ERROR: APP_NAME in .gitlab-ci.yml and <service_name>-env-custom.sh should be same!"
    exit 1
fi

if [ "$1" = "start" ]; then
  echo "Starting application..."
  cd "${PRIVACERA_HOME}/scripts"
  ./app-start-script.sh start
  echo "Done!!!"
fi
exec "$@"