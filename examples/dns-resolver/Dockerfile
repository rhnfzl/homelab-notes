FROM alpine:3.24.4

RUN apk add --no-cache unbound bind-tools

COPY unbound.conf /example/unbound.conf
RUN unbound-checkconf /example/unbound.conf

USER unbound
ENTRYPOINT ["/usr/sbin/unbound", "-d", "-c", "/example/unbound.conf"]
