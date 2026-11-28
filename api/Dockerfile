# Build context is this directory:  docker build -t azubi-api api/
# The build stage runs on the builder's own CPU and cross-compiles, so the
# amd64 and arm64 images both build quickly without emulation.
FROM --platform=$BUILDPLATFORM golang:1.26-alpine AS build
ARG TARGETOS TARGETARCH
WORKDIR /src

# Dependencies first, so this layer is reused until go.mod changes.
COPY go.mod go.sum ./
RUN go mod download

COPY *.go ./
# CGO off: the SQLite driver is pure Go, so the binary is static and runs on
# an image with no C library.
RUN CGO_ENABLED=0 GOOS=$TARGETOS GOARCH=$TARGETARCH go build -trimpath -ldflags="-s -w" -o /azubi-api .

# An empty directory the unprivileged user owns, to mount the volume over.
RUN mkdir /data && chown 65532:65532 /data

# Distroless: no shell and no package manager, runs as user 65532.
FROM gcr.io/distroless/static-debian12:nonroot
COPY --from=build /azubi-api /azubi-api
COPY --from=build --chown=65532:65532 /data /data
VOLUME /data
EXPOSE 8080
ENTRYPOINT ["/azubi-api"]
