FROM debian:trixie-slim@sha256:faa19aad47c2bab02ff384beff2e98af8a452d6a089015a639b502e123d48979
# Links the ghcr package to the repository.
LABEL org.opencontainers.image.source=https://github.com/taradix/taramx

ARG DEBIAN_FRONTEND=noninteractive
ENV LC_ALL C

# Add groups and users before installing Postfix to not break compatibility
RUN groupadd -g 102 postfix \
  && groupadd -g 103 postdrop \
  && useradd -g postfix -u 101 -d /var/spool/postfix -s /usr/sbin/nologin postfix \
  && apt-get update && apt-get install -y --no-install-recommends \
	ca-certificates \
	curl \
	dnsutils \
	libsasl2-modules \
	postfix \
	postfix-pcre \
	sasl2-bin \
	tzdata \
	&& rm -rf /var/lib/apt/lists/* \
	&& touch /etc/default/locale \
  && printf '#!/bin/bash\n/usr/sbin/postconf -c /opt/postfix/conf "$@"' > /usr/local/sbin/postconf \
  && chmod +x /usr/local/sbin/postconf

COPY conf/smtpd.conf \
  /etc/sasl2/
COPY postfix.sh \
  /opt/

RUN rm -rf /tmp/* /var/tmp/*

HEALTHCHECK \
  --start-period=10s \
  --interval=10s \
  --timeout=5s \
  CMD ! /usr/lib/postfix/sbin/master -t

CMD ["/opt/postfix.sh"]
