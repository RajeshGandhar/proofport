# NOT BUILT OR RUN: the machine this was written on has no Docker. See DECISIONS.md 1.
# Debian 13 packages GnuCOBOL 3.2 as gnucobol3.
# docker build -t proofport -f docker/Dockerfile . && docker run --rm proofport
FROM node:24-trixie-slim
RUN apt-get update \
 && apt-get install -y --no-install-recommends gnucobol3 gcc libdb-dev python3 \
 && rm -rf /var/lib/apt/lists/*
WORKDIR /proofport
COPY . .
CMD ["python3", "verify.py", "--quick"]
