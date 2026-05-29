FROM python:3.10-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /src

COPY requirements.txt /src/requirements.txt
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r /src/requirements.txt

COPY . /src

# Generate gRPC stubs from proto file into intent_grpc/
RUN python -m grpc_tools.protoc \
    -I/src/proto \
    --python_out=/src/app/clients/intent_grpc \
    --grpc_python_out=/src/app/clients/intent_grpc \
    /src/proto/intent_service.proto && \
    # Fix import path in generated grpc file (grpc_tools uses absolute imports)
    sed -i 's/^import intent_service_pb2/from app.clients.intent_grpc import intent_service_pb2/' \
        /src/app/clients/intent_grpc/intent_service_pb2_grpc.py

EXPOSE 8000

CMD ["python", "run.py"]
