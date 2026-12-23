FROM golang:1.26.4 AS build
WORKDIR /src
COPY . .
RUN go test ./... && CGO_ENABLED=0 go build -o /out/server ./server && CGO_ENABLED=0 go build -o /out/client ./client

FROM alpine:3.20
COPY --from=build /out/server /usr/local/bin/server
EXPOSE 9000
CMD ["server", "-addr", ":9000"]