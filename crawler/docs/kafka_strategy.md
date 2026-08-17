# Messaging Queue Strategy: Is Kafka Needed?

사용자 질문: *"DB 파이프라인 구성 시 Kafka를 사용할 여지가 있는가?"*

**결론: 네, 매우 강력한 여지가 있습니다.** 특히 현재 추구하시는 **ELT (Extract-Load-Transform)** 구조와 추후 **확장성(Expansion)** 을 고려할 때, Kafka는 이상적인 백본(Backbone)이 될 수 있습니다.

## 1. Current vs. Kafka Architecture

### Current (Direct HTTP)
`Collector` -> (HTTP) -> `Storage API` -> `DB`
- **장점**: 구현이 매우 단순, 즉각적인 피드백(저장 성공/실패 확인).
- **단점**: 
    - Storage 서버가 죽으면 수집도 멈추거나 데이터 유실 가능.
    - 추후 "Processor"가 실시간으로 데이터를 가공하려면 DB를 계속 폴링(Polling)해야 함.

### With Kafka (Event Driven)
`Collector` -> (Topic: `raw_projects`) -> **Kafka**
                                        |-> `Storage Consumer` -> `DB`
                                        |-> `Processor Consumer` -> `Analysis` -> `DB Update`
- **장점**:
    - **Decoupling**: 수집기는 저장소가 살아있든 죽어있든 상관없이 데이터만 던지면 됨.
    - **Backpressure**: 수집량이 폭증해도 Kafka가 버퍼 역할을 하여 DB 부하 조절.
    - **Fan-out**: 수집된 데이터 하나를 '저장소', '가공기', '알림봇' 등 여러 곳에서 동시에 소비 가능.

## 2. When to Adopt?

| 단계 | 추천 아키텍처 | 이유 |
| :--- | :--- | :--- |
| **Phase 1 (MVP)** | **HTTP API** (Current) | 개발 속도 우선. 운영 복잡도 최소화. |
| **Phase 2 (Processing)** | **Redis Queue / Celery** | 가공 작업(Processor)의 비동기 처리가 필요할 때. Kafka보다 가벼움. |
| **Phase 3 (Scale)** | **Apache Kafka** | 여러 국가 데이터가 동시에 쏟아지거나, 데이터 파이프라인이 복잡해질 때. |

## 3. Recommendation

**"지금 당장 Kafka를 도입하기보다는, Kafka가 들어갈 자리를 비워두는 설계를 추천합니다."**

현재 `CollectorPipeline` 코드를 보면:
```python
# collector/src/pipelines.py
requests.post(self.api_url, json=data)
```
이 부분만 나중에 이렇게 바꾸면 바로 Kafka로 전환됩니다:
```python
# Future Kafka Producer
producer.send('raw_projects', value=data)
```

**제안**:
1. 현재는 **HTTP 방식**으로 빠르게 데이터 흐름을 뚫습니다.
2. `Processor`를 붙일 때, 비동기 처리를 위해 **Celery (Redis)** 를 먼저 도입하거나, 트래픽이 많다면 그때 **Kafka**를 배치합니다.
3. 설계 문서상(`docs/kafka_strategy.md`)에 *"이 구간은 추후 Pub/Sub으로 대체됨"* 이라고 명시해두면 충분합니다.
