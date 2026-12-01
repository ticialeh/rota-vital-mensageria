<div align="center">

# Rota Vital · Mensageria

### Comunicação assíncrona com fila compatível com Amazon SQS

**ElasticMQ · Python · boto3 · Docker**

![CESAR School](https://img.shields.io/badge/CESAR_School-000000?style=for-the-badge)
![ADS](https://img.shields.io/badge/ADS-Infraestrutura_de_Software-orange?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-ElasticMQ-2496ED?style=flat-square&logo=docker&logoColor=white)

**Atividade Individual 2 · Unidade II · 2026.2**

**Autora: Letícia Gomes da Silva**

</div>

---

## Sumário

1. [Visão geral](#1-visão-geral)
2. [Arquitetura e estrutura](#2-arquitetura-e-estrutura)
3. [Pré-requisitos](#3-pré-requisitos)
4. [Como executar](#4-como-executar)
5. [Experimentos e evidências](#5-experimentos-e-evidências)
6. [Respostas às perguntas](#6-respostas-às-perguntas)
7. [Uso de Inteligência Artificial](#7-uso-de-inteligência-artificial)
8. [Checklist de entrega](#8-checklist-de-entrega)

---

## 1. Visão geral

O projeto demonstra uma comunicação assíncrona utilizando uma fila compatível com a API do Amazon SQS. Um produtor publica solicitações de transporte de hemocomponentes, e consumidores recebem, processam e confirmam as mensagens.

O experimento utiliza **ElasticMQ**, executado localmente em Docker, como alternativa ao Amazon SQS, sem necessidade de conta AWS.

### Conceitos demonstrados

| Conceito | Aplicação no projeto |
|---|---|
| Comunicação assíncrona | O produtor publica mensagens sem aguardar o processamento. |
| Confirmação | A mensagem é apagada somente após processamento bem-sucedido. |
| Distribuição do trabalho | Dois consumidores podem retirar mensagens da mesma fila. |
| Entrega pelo menos uma vez | Mensagens não confirmadas podem ser entregues novamente. |
| Visibility timeout | Mensagens recebidas ficam temporariamente invisíveis. |
| Mensagem inválida | Pedido sem `requisicaoId` falha no processamento e não é apagado. |

---

## 2. Arquitetura e estrutura

### Fluxo

```mermaid
flowchart LR
    A[Produtor Python] -->|Publica pedidos| B[(Fila guias · ElasticMQ)]
    B --> C[Consumidor 1]
    B --> D[Consumidor 2]
    C -->|Processa e confirma| B
    D -->|Processa e confirma| B
```

O produtor envia 20 mensagens válidas e uma inválida. Os consumidores retiram mensagens da fila, geram a identificação da guia e apagam a mensagem quando o processamento termina. A mensagem inválida é mantida para permitir uma nova tentativa.

### Estrutura do projeto

```text
rota-vital-mensageria/
├── evidencias/
│   ├── 01-fila-criada.png
│   ├── 02-um-consumidor-reentrega.png
│   ├── 03-dois-consumidores-reentrega.png
│   └── README.md
├── consumidor.py
├── produtor.py
├── setup_fila.py
├── docker-compose.yml
├── requirements.txt
└── README.md
```

---

## 3. Pré-requisitos

| Ferramenta | Finalidade | Verificação |
|---|---|---|
| Docker Desktop | Executar o ElasticMQ | `docker --version` |
| Python 3.12 | Executar produtor e consumidores | `python --version` |
| VS Code | Abrir e editar o projeto | — |

---

## 4. Como executar

### Passo 1 · Abrir o projeto

Extraia o ZIP e abra a pasta no VS Code. Abra um terminal dentro da pasta do projeto.

### Passo 2 · Instalar a dependência

```bash
python -m pip install -r requirements.txt
```

### Passo 3 · Subir o ElasticMQ

```bash
docker compose up -d
```

Verifique se está rodando:

```bash
docker compose ps
```

### Passo 4 · Criar a fila

```bash
python setup_fila.py
```

A fila `guias` será criada com `VisibilityTimeout` de 15 segundos.

### Passo 5 · Iniciar os consumidores

Abra **dois terminais** no VS Code. Em cada um, execute:

```bash
python consumidor.py
```

Deixe os dois processos ativos. Cada consumidor imprime seu PID, permitindo identificar qual processou cada guia.

### Passo 6 · Publicar as mensagens

Em um terceiro terminal, execute:

```bash
python produtor.py
```

O produtor publica 21 mensagens: 20 pedidos válidos e uma mensagem inválida.

### Passo 7 · Observar o comportamento

- Observe os dois consumidores dividindo o processamento.
- Compare os PIDs exibidos.
- Observe o processamento das guias válidas.
- A mensagem inválida falha porque não possui `requisicaoId`.
- Como não foi apagada, pode ser recebida novamente após o visibility timeout. A contagem de tentativas pode ser observada nos logs.

Para interromper os consumidores, use `Ctrl+C` em cada terminal.

### Passo 8 · Encerrar o ambiente

```bash
docker compose down
```

---

## 5. Experimentos e evidências

As capturas abaixo registram a execução real do experimento.

### Evidência 01 · Fila criada

O Docker Compose inicia o container do ElasticMQ e o script cria a fila `guias`. A saída exibe a QueueUrl retornada.

![Container ElasticMQ ativo e fila criada](evidencias/01-fila-criada.png)

### Evidência 02 · Um consumidor e reentrega

O produtor envia 21 mensagens (20 válidas e uma inválida). O consumidor processa as guias válidas e a mensagem sem `requisicaoId` falha, permanece na fila e volta a ser recebida, com a contagem de tentativas aumentando.

![Um consumidor processando mensagens e repetindo a inválida](evidencias/02-um-consumidor-reentrega.png)

### Evidência 03 · Dois consumidores

Dois processos consumidores, identificados por PIDs distintos, recebem mensagens da mesma fila. A captura registra a distribuição do processamento e a repetição da mensagem inválida.

![Dois consumidores dividindo mensagens e reentrega](evidencias/03-dois-consumidores-reentrega.png)

As capturas demonstram a fila, o envio das mensagens, o processamento, a confirmação das mensagens válidas e a reentrega da inválida. A distribuição e a ordem podem variar a cada execução, pois se trata de uma fila Standard.

---

## 6. Respostas às perguntas

### 1. Por que o consumidor só apaga a mensagem depois de processar? O que aconteceria se apagasse antes?

O consumidor apaga a mensagem depois que o processamento termina para garantir que ela não seja perdida caso ocorra uma falha. Se apagasse antes, e o processamento falhasse, a mensagem não estaria mais disponível na fila, causando perda do pedido.

### 2. Com dois consumidores, como as mensagens se dividiram? A ordem foi mantida? O que a documentação do SQS diz sobre ordem nas filas padrão?

Com dois consumidores ativos, as mensagens podem ser distribuídas entre os processos, de acordo com qual consumidor consegue receber e processar cada mensagem. A divisão não precisa ser igual e a ordem não é garantida em filas Standard. O Amazon SQS Standard prioriza alta disponibilidade e escalabilidade, podendo entregar mensagens fora da ordem original.

### 3. A fila padrão garante entrega pelo menos uma vez, e a mesma mensagem pode chegar duas vezes. O que isso exige do consumidor? Como vocês o tornariam idempotente?

O consumidor deve estar preparado para processar a mesma mensagem mais de uma vez, sem gerar efeitos duplicados. Para torná-lo idempotente, seria possível registrar o identificador da requisição já processada em um banco de dados e verificar esse registro antes de realizar novamente a operação. Assim, uma mensagem repetida não geraria uma segunda guia.

### 4. Expliquem o visibility timeout com o que viram na mensagem inválida. Para que serve uma DLQ?

O visibility timeout é o período em que uma mensagem recebida fica temporariamente invisível para os demais consumidores. Se ela não for apagada durante esse período, poderá voltar a ser disponibilizada. No experimento, a mensagem inválida não é apagada, então pode ser recebida novamente após o timeout. Uma DLQ (Dead Letter Queue) serve para armazenar mensagens que falharam repetidamente, evitando que continuem interferindo no processamento normal.

### 5. No Rota Vital, qual a diferença entre o hospital chamar a emissão de guia diretamente (síncrono) e passar por uma fila (assíncrono)? O que se ganha e o que se perde?

Na comunicação síncrona, o hospital precisa aguardar a resposta do serviço de emissão da guia, o que pode aumentar o tempo de espera e gerar dependência de disponibilidade. Na comunicação assíncrona, o pedido é enviado para uma fila e pode ser processado posteriormente. Isso melhora o desacoplamento, permite absorver picos de demanda e facilita novas tentativas em caso de falha.

Por outro lado, a resposta não é imediata, o sistema fica mais complexo e é necessário acompanhar o estado do processamento, lidar com mensagens duplicadas e garantir que os pedidos não sejam perdidos.

---

## 7. Uso de Inteligência Artificial

Declaração de utilização de IA conforme a política institucional PO-CESAR-021.

| Item | Descrição |
|---|---|
| Ferramenta | ChatGPT (OpenAI) |
| Finalidade | Apoio na organização do projeto, elaboração da documentação README e estruturação dos scripts de produtor, consumidor e configuração da fila. |
| Validação | Os scripts e instruções devem ser executados e conferidos localmente pelo estudante. As evidências documentam a execução real. |

---

## 8. Checklist de entrega

- [ ] ElasticMQ iniciado no Docker.
- [ ] Fila `guias` criada com visibility timeout de 15 segundos.
- [ ] Produtor publica 20 mensagens válidas e uma inválida.
- [ ] Consumidor processa e apaga mensagens válidas.
- [ ] Dois consumidores executados simultaneamente.
- [ ] Reentrega da mensagem inválida observada.
- [ ] Cinco perguntas respondidas.
- [x] Prints reais adicionados em `evidencias/`.
- [ ] Vídeo de até 3 minutos gravado mostrando fila, consumidores e mensagem inválida.
- [ ] Repositório publicado e link enviado no Classroom.

---

<div align="center">

**Rota Vital · Atividade Individual 2 · Infraestrutura de Software · CESAR School · 2026.2**

*Letícia Gomes da Silva*

</div>
