import boto3

sqs = boto3.client(
    "sqs", endpoint_url="http://localhost:9324", region_name="us-east-1",
    aws_access_key_id="x", aws_secret_access_key="x"
)
try:
    result = sqs.create_queue(
        QueueName="guias",
        Attributes={"VisibilityTimeout": "15"}
    )
    print("Fila criada:", result["QueueUrl"])
except sqs.exceptions.QueueNameExists:
    print("Fila já existe.")
except Exception:
    # Idempotent setup: get queue first, create only if absent.
    try:
        print("Fila existente:", sqs.get_queue_url(QueueName="guias")["QueueUrl"])
    except Exception as e:
        print("Falha ao criar/verificar fila:", e)
        raise
