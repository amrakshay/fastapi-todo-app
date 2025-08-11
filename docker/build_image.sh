#!/bin/bash

set -x
HUB=587946681758.dkr.ecr.us-east-1.amazonaws.com
IMG=paig-child
TAG=latest

while getopts h:i:t:e: flag
do
    case "${flag}" in
        h) DOCKER_HUB=${OPTARG};;
        i) DOCKER_IMG=${OPTARG};;
        t) DOCKER_TAG=${OPTARG};;
        e) EXTRA_OPTS=${OPTARG};;
        *) echo "Invalid option: -$flag" >&2
           exit 1
           ;;
    esac
done

if [ -z "${DOCKER_HUB}" ]; then
  DOCKER_HUB=$HUB
fi

if [ -z "${DOCKER_TAG}" ]; then
  DOCKER_TAG=$TAG
fi

if [ -z "${DOCKER_IMG}" ]; then
  DOCKER_IMG=${IMG}
fi

APP_NAME="${DOCKER_IMG#paig/}"

if [ -z "${DOCKER_HUB}" ]; then
  DOCKER_NAME_TAG="$DOCKER_IMG:$DOCKER_TAG"
else
  DOCKER_NAME_TAG="$DOCKER_HUB/$DOCKER_IMG:$DOCKER_TAG"
fi

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )"
cd "${SCRIPT_DIR}/.." || exit

DOMAIN_NAME="paig-dev"
DOMAIN_OWNER_ACCOUNT="404161567776"
REGION="us-east-1"

echo "Getting CodeArtifact token"
CODEARTIFACT_AUTH_TOKEN=$(aws codeartifact get-authorization-token \
  --domain $DOMAIN_NAME \
  --domain-owner $DOMAIN_OWNER_ACCOUNT \
  --region $REGION \
  --query authorizationToken \
  --output text)

CODEARTIFACT_URL="https://aws:$CODEARTIFACT_AUTH_TOKEN@$DOMAIN_NAME-$DOMAIN_OWNER_ACCOUNT.d.codeartifact.$REGION.amazonaws.com/pypi/pypi-store/simple/"

docker build \
  --file ./docker/Dockerfile ${EXTRA_OPTS} \
  --build-arg APP_NAME="${APP_NAME}" \
  --build-arg CODEARTIFACT_URL="${CODEARTIFACT_URL}" \
  -t "${DOCKER_NAME_TAG}" .
