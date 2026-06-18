FROM flink:1.16.0-scala_2.12

# Install Python, JDK and build deps required by some Python packages
USER root
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
       python3 python3-pip ca-certificates curl \
       default-jdk build-essential pkg-config \
    && ln -sf /usr/bin/python3 /usr/bin/python \
    && mkdir -p /opt/java && \
       if [ -d "/usr/lib/jvm/java-11-openjdk-amd64" ]; then ln -sf /usr/lib/jvm/java-11-openjdk-amd64 /opt/java/openjdk; fi

# Install required Python packages (avoid heavy optional deps when possible)
RUN pip3 install --no-cache-dir pandas sqlalchemy psycopg2-binary

# Install pyflink separately only if needed at runtime; installation of full
# apache-flink Python package can pull native build deps (pemja) which require
# JDK headers. If issues persist, consider installing a compatible wheel or
# running the job via a client Python environment.
RUN pip3 install --no-cache-dir apache-flink==1.16.0 || true

USER root

# Download Flink Kafka connector and PostgreSQL JDBC into Flink userlib so
# the connector factory is available at runtime. Try multiple candidate URLs
# and continue even if some downloads fail (build logs will show successes).
RUN mkdir -p /opt/flink/usrlib \
   && set -ex \
   && cd /opt/flink/usrlib \
   && (curl -fSL -o flink-connector-kafka_2.12-1.16.0.jar https://repo1.maven.org/maven2/org/apache/flink/flink-connector-kafka_2.12/1.16.0/flink-connector-kafka_2.12-1.16.0.jar || true) \
   && (curl -fSL -o flink-sql-connector-kafka_2.12-1.16.0.jar https://repo1.maven.org/maven2/org/apache/flink/flink-sql-connector-kafka_2.12/1.16.0/flink-sql-connector-kafka_2.12-1.16.0.jar || true) \
   && (curl -fSL -o postgresql-42.6.0.jar https://repo1.maven.org/maven2/org/postgresql/postgresql/42.6.0/postgresql-42.6.0.jar || true) || true
