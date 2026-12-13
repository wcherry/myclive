# syntax=docker/dockerfile:1
# Clive: dashboard + API in one binary.
#   docker compose up -d --build
FROM rust:1.95-slim-bookworm AS build
WORKDIR /src
COPY . .
# Cache mounts keep rebuilds on a low-power server incremental.
RUN --mount=type=cache,target=/usr/local/cargo/registry \
    --mount=type=cache,target=/src/target \
    cargo build --release --locked -p clive \
 && cp target/release/clive /clive

FROM debian:bookworm-slim
RUN apt-get update \
 && apt-get install -y --no-install-recommends ca-certificates tzdata \
 && rm -rf /var/lib/apt/lists/* \
 && useradd --system --uid 10001 --home-dir /app clive \
 && mkdir -p /app/data && chown clive /app/data
COPY --from=build /clive /usr/local/bin/clive
WORKDIR /app
USER clive
ENV CONFIG_FILE=/app/clive.toml
EXPOSE 8080
ENTRYPOINT ["clive"]
CMD ["serve"]
