# BioGears в контейнере: сборка из исходников без vcpkg и без Windows.
#
# ВАЖНО: конфиг НЕ проверялся в этой итерации (Docker Desktop на машине не запущен).
# Проверено только, что пакеты xsdcxx/libeigen3-dev/libxerces-c-dev существуют в Ubuntu 22.04.
#
#   docker build -f docker/Dockerfile -t biogears:8.2 .
#   docker run --rm -v "%cd%/out:/out" biogears:8.2
#
# Ожидаемый результат: в ./out появится CSV прогона сценария и лог.

FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y --no-install-recommends \
        build-essential \
        cmake \
        ninja-build \
        git \
        ca-certificates \
        libxerces-c-dev \
        libeigen3-dev \
        xsdcxx \
    && rm -rf /var/lib/apt/lists/*

ARG BIOGEARS_REF=trunk

RUN git clone --depth 1 --branch ${BIOGEARS_REF} https://github.com/BioGearsEngine/core.git /opt/biogears

WORKDIR /opt/biogears-build

RUN cmake -S /opt/biogears -B /opt/biogears-build -G Ninja \
        -DCMAKE_BUILD_TYPE=Release \
        -DBiogears_BUILD_HOWTOS=OFF \
    && cmake --build /opt/biogears-build --target bg-cli -j"$(nproc)"

COPY docker/run-scenario.sh /usr/local/bin/run-scenario.sh
RUN chmod +x /usr/local/bin/run-scenario.sh

WORKDIR /opt/biogears-build
ENTRYPOINT ["/usr/local/bin/run-scenario.sh"]
