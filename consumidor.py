import json
import os
import boto3

sqs = boto3.client(
    "sqs", endpoint_url="http://localhost:9324", region_name="us-east-1",
    aws_access_key_id="x", aws_secret_access_key="x"
)
url = sqs.get_queue_url(QueueName="guias")["QueueUrl"]

def processar(pedido):
    if "requisicaoId" not in pedido:
        raise ValueError("mensagem sem requisicaoId")
    print(f"PID {os.getpid()} | guia G-{pedido['requisicaoId']} | hospital {pedido.get('hospital')}")

print(f"Consumidor iniciado (PID {os.getpid()}). Ctrl+C para parar.")
while True:
    resp = sqs.receive_message(
        QueueUrl=url, MaxNumberOfMessages=10, WaitTimeSeconds=10,
        MessageSystemAttributeNames=["ApproximateReceiveCount"]
    )
    for m in resp.get("Messages", []):
        try:
            pedido = json.loads(m["Body"])
            processar(pedido)
            # Só remove após processamento bem-sucedido.
            sqs.delete_message(QueueUrl=url, ReceiptHandle=m["ReceiptHandle"])
        except Exception as e:
            tentativas = m.get("Attributes", {}).get("ApproximateReceiveCount", "?")
            print(f"Falhou; mensagem não apagada e poderá voltar | tentativas={tentativas} | erro={e}")
