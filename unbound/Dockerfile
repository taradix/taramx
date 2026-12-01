FROM alpinelinux/unbound:latest@sha256:0e9b0f32430f92bbc71af89aa900e97737b113fb29b9ba2f22cecd8d40a7ab41
# Links the ghcr package to the repository.
LABEL org.opencontainers.image.source=https://github.com/taradix/taramx

RUN apk add --update --no-cache \
  curl \
  bash \
  bind-tools \
  && install -d -g unbound -m 775 /etc/unbound

COPY docker-healthcheck.sh /
HEALTHCHECK --interval=30s --timeout=30s CMD [ "/docker-healthcheck.sh" ]

COPY docker-entrypoint.sh /
ENTRYPOINT ["/docker-entrypoint.sh"]

EXPOSE 53/udp 53/tcp

CMD ["/usr/sbin/unbound"]
