#!/bin/bash
#
# Copyright (C)  Global Tenet, Inc DBA Privacera  All Rights Reserved.
#
# NOTICE:  All information contained herein is, and remains
# the property of Privacera and its suppliers, if any.  The
# intellectual and technical concepts contained herein are
# proprietary to Privacera and its suppliers and may be covered by
# U.S. and Foreign Patents, patents in process, and are protected
# by trade secret or copyright law. Dissemination of this information
# or reproduction of this material is strictly forbidden unless prior
# written permission is obtained from Privacera.

set -a
function usage {
    echo "$0 <[start|stop|status>"
}

. "${PRIVACERA_HOME}"/scripts/app-env-custom.sh
. "${PRIVACERA_HOME}"/scripts/*-env-custom.sh


if [ -d "${PRIVACERA_HOME}/cust-conf" ]; then
  # Check if global-override-env-custom.sh exists and is a regular file
  if [ -f "${PRIVACERA_HOME}/cust-conf/global-override-env-custom.sh" ]; then
    . "${PRIVACERA_HOME}/cust-conf/global-override-env-custom.sh"
  else
    echo "Warning: File '${PRIVACERA_HOME}/cust-conf/global-override-env-custom.sh' does not exist or is not a regular file."
  fi

  # Check if override-env-custom.sh exists and is a regular file
  if [ -f "${PRIVACERA_HOME}/cust-conf/override-env-custom.sh" ]; then
    . "${PRIVACERA_HOME}/cust-conf/override-env-custom.sh"
  else
    echo "Warning: File '${PRIVACERA_HOME}/cust-conf/override-env-custom.sh' does not exist or is not a regular file."
  fi
fi

if [ "$ENABLE_DEBUG_LOGS_FOR_SCRIPT" = "true" ]; then
    set -x
fi

if [ $# -lt 1 ]; then
    usage
    exit 1
fi

cmd=$1
appname=${APP_NAME}

if [ "$cmd" != "start" ] && [ "$cmd" != "stop" ] && [ "$cmd" != "status" ]; then
    echo "ERROR: Invalid command sent to $0. Command is $cmd"
    usage
    exit 1
fi

HOME_DIR=/workdir/${appname}
cd "$HOME_DIR" || { echo "ERROR: changing directory to ${HOME_DIR}"; exit 1; }

# Database initialization function
initialize_database() {
    echo "=== Database Initialization ==="
    
    # Check if alembic.ini exists
    if [ ! -f "alembic.ini" ]; then
        echo "ERROR: alembic.ini not found. Database migrations cannot be run."
        exit 1
    fi
    
    # Check if alembic directory exists
    if [ ! -d "alembic" ]; then
        echo "ERROR: alembic directory not found. Database migrations cannot be run."
        exit 1
    fi
    
    echo "Running database migrations..."
    
    # Run database migrations using python -m alembic for proper module resolution
    if python3 -m alembic upgrade head; then
        echo "✅ Database migrations completed successfully"
    else
        echo "❌ Database migration failed"
        exit 1
    fi
    
    echo "=== Database Ready ==="
}

# Only initialize database on start command
if [ "$cmd" == "start" ]; then
    initialize_database
fi

if [ "${APP_TRACING_ENABLED}" == "true" ]; then
  echo "OpenTelemetry is enabled"
  opentelemetry-instrument \
    --service_name ${OTEL_SERVICE_NAME:=${APP_NAME}} \
    --traces_exporter ${OTEL_TRACES_EXPORTER:="otlp"} \
    --metrics_exporter ${OTEL_METRICS_EXPORTER:="otlp"} \
    --logs_exporter ${OTEL_LOGS_EXPORTER:="otlp"} \
    --exporter_otlp_protocol ${OTEL_EXPORTER_OTLP_PROTOCOL:="http/protobuf"} \
    --exporter_otlp_endpoint ${OTEL_EXPORTER_OTLP_ENDPOINT:="http://opentelemetry-collector.monitoring.svc.cluster.local:4318"} \
    --resource_attributes ${OTEL_RESOURCE_ATTRIBUTES:="deployment.environment=${GLOBAL_ENV:="UNKNOWN"},service.namespace=${GLOBAL_NAMESPACE:="UNKNOWN"},service.instance.id=${HOSTNAME:="UNKNOWN"}"} ${OTEL_EXTRA_OPTS} \
    python3 server.py
else
  python3 server.py
fi