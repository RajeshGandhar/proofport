# The quick acceptance checks on Linux: GnuCOBOL 3.2 built from its source archive, Node 24, an ordinary user.
#
#   docker build -t proofport -f docker/Dockerfile .
#   docker run --rm --network none proofport
#
# GnuCOBOL is built from source because distributions package different versions (Ubuntu 24.04 has 3.1.2).
# The checks must not run as root: check 5 plants an input file that nobody may read, and root can read anything.
FROM node:24-bookworm-slim AS node

FROM ubuntu:24.04
ARG GNUCOBOL_URL=https://sourceforge.net/projects/gnucobol/files/gnucobol/3.2/gnucobol-3.2.tar.xz/download
ARG GNUCOBOL_SHA256=3bb48af46ced4779facf41fdc2ee60e4ccb86eaa99d010b36685315df39c2ee2
RUN apt-get update \
 && apt-get install -y --no-install-recommends ca-certificates curl xz-utils gcc make libc6-dev libgmp-dev libdb-dev python3 \
 && rm -rf /var/lib/apt/lists/*
RUN curl -fsSL -o /tmp/gnucobol.tar.xz "$GNUCOBOL_URL" \
 && echo "$GNUCOBOL_SHA256  /tmp/gnucobol.tar.xz" | sha256sum -c - \
 && tar -xf /tmp/gnucobol.tar.xz -C /tmp \
 && cd /tmp/gnucobol-3.2 && ./configure --without-curses && make -j"$(nproc)" && make install && ldconfig \
 && rm -rf /tmp/gnucobol.tar.xz /tmp/gnucobol-3.2
COPY --from=node /usr/local/bin/node /usr/local/bin/node
COPY --from=node /usr/local/lib/node_modules /usr/local/lib/node_modules
RUN ln -s ../lib/node_modules/npm/bin/npm-cli.js /usr/local/bin/npm \
 && useradd --create-home proofport \
 && install -d -o proofport -g proofport /proofport
WORKDIR /proofport
COPY --chown=proofport:proofport . .
USER proofport
RUN cd modern && npm ci --ignore-scripts
CMD ["python3", "verify.py", "--quick"]
