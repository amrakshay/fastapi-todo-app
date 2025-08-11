FROM python:3.11.9-slim-bullseye

ARG APP_NAME
ARG CODEARTIFACT_URL

ENV APP_NAME=${APP_NAME}
ENV PRIVACERA_HOME=/workdir/${APP_NAME}

RUN mkdir -p ${PRIVACERA_HOME}
RUN mkdir -p ${PRIVACERA_HOME}  /entrypoint
COPY docker/entrypoint/entrypoint.sh /entrypoint/
# Set /workdir/todo-portal as the working directory
WORKDIR $PRIVACERA_HOME

# Copy Python files
COPY src/ src/
COPY main.py main.py
COPY server.py server.py

RUN mkdir -p ${PRIVACERA_HOME}/logs
RUN mkdir -p ${PRIVACERA_HOME}/conf
COPY conf/default-* conf/

COPY scripts/ scripts/

# Copy Alembic migration files and configuration
COPY alembic/ alembic/
COPY alembic.ini .

COPY requirements.txt .

#Copy version file
COPY version.txt .

RUN apt update \
 && apt install -y --no-install-recommends vim \
 && apt clean

RUN pip3 config set global.index-url ${CODEARTIFACT_URL}

RUN pip3 install --upgrade pip \
 && pip3 install -r requirements.txt --no-cache-dir \
 && opentelemetry-bootstrap -a install

# Copy todo-portal app config file
COPY conf/default_config.yaml conf/

# Set variables to use custom config file
ENV PAIG_DEPLOYMENT=default
ENV EXT_CONFIG_PATH=cust-conf

# Note: Removed paig-server installation as we're building a standalone todo app

# Run the application
ENTRYPOINT ["/entrypoint/entrypoint.sh"]
CMD ["start"]
