# Stufe 1: TinyASR-Bibliothek übersetzen und Modell holen (fester Stand, nur die nötigen Dateien)
FROM rust:1-slim-trixie AS build
ARG TINYASR_COMMIT=c2e03f26442ab2e4b9e14c3919a85eede2f86d84
RUN apt-get update && apt-get install -y --no-install-recommends git ca-certificates \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /src
RUN git init -q . \
    && git remote add origin https://github.com/dkaraush/tinyasr.git \
    && git sparse-checkout set --no-cone /Cargo.toml /README.md /LICENSE /src/ /include/ \
        /models/fr-de.tzf.gz /models/silero_vad.onnx.gz \
    && git fetch -q --depth 1 --filter=blob:none origin "${TINYASR_COMMIT}" \
    && git checkout -q FETCH_HEAD
RUN cargo rustc --lib --release --features c-api --crate-type cdylib \
    && gunzip models/fr-de.tzf.gz models/silero_vad.onnx.gz

# Stufe 2: schlankes Laufzeit-Image
FROM python:3.13-slim-trixie
RUN pip install --no-cache-dir wyoming==1.12.0
COPY --from=build /src/target/release/libtinyasr.so /src/LICENSE /app/
COPY --from=build /src/models/fr-de.tzf /src/models/silero_vad.onnx /app/models/
COPY erkenner.py server.py /app/
WORKDIR /app
ENV PYTHONUNBUFFERED=1
CMD ["python3", "/app/server.py"]
