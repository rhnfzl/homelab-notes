ARG TARGETARCH

FROM scratch AS wal-g-arm64
ADD --checksum=sha256:b137200f2adef0787ac5b460d0c2be56be0284811bbb42f5f8819daa82058223 https://github.com/wal-g/wal-g/releases/download/v3.0.10/wal-g-pg-22.04-aarch64 /wal-g

FROM scratch AS wal-g-amd64
ADD --checksum=sha256:ef16ca5fc079feab65c79cfdb75d80ce0d84622a3ab25b1fd2c8a3b9f1e0d9e5 https://github.com/wal-g/wal-g/releases/download/v3.0.10/wal-g-pg-22.04-amd64 /wal-g

FROM wal-g-${TARGETARCH} AS wal-g-release

FROM postgres:16.15-trixie
COPY --from=wal-g-release --chmod=0755 /wal-g /usr/local/bin/wal-g
RUN install -d -m 0700 -o postgres -g postgres /var/lib/wal-g && wal-g --version
