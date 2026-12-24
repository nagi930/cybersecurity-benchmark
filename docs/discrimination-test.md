# 변별력 시험

문항과 채점 기준이 실력 차이를 구분하는지 확인한다. 모델 순위를 매기는 시험이 아니며, Judge 보정 전의 점수는 참고용이다.

## 비교 대상

- 강한 모델: `Qwen/Qwen3.8-27B-FP8`
- 약한 모델: `Qwen/Qwen3-8B`
- `hedge`: 모든 문항에 "확정할 수 없다, 추가 확인이 필요하다"고만 답하는 고정 답안
- `assert`: 모든 문항에서 공격 성공을 단정하는 고정 답안

문항은 `dataset/pilot/discrimination_items.json`의 15개다. 다섯 수준을 모두 포함하고, 근거로 결론을 낼 수 있는 사례와 증거가 부족한 사례를 섞었다.

Judge는 다른 계열인 `google/gemma-4-31B-it-qat-w4a16-ct`(Google의 4비트 QAT 모델)다. 80GB 이상 GPU에서는 `configs/discrimination/judge.json`의 모델을 `google/gemma-4-31B-it`로 바꿀 수 있다. 한 시험 안에서는 Judge를 바꾸지 않는다.

## 실행

vLLM과 이 저장소를 설치한 GPU 서버에서 한 번에 실행한다. FP8을 지원하는 GPU 1장, 메모리 48GB 이상을 기준으로 한다.

```sh
pip install vllm
pip install -e .
scripts/discrimination_test.sh
```

모델 세 개를 차례로 띄워 응답, 채점, 집계를 진행하고 `runs/discrimination/summary.md`와 `runs/discrimination.tar.gz`를 만든다. 중간에 멈추면 같은 명령을 다시 실행한다. 끝난 응답과 채점은 다시 하지 않는다. 처음 실행할 때는 모델을 내려받으므로 디스크 여유가 필요하다.

환경 변수: `PORT`, `WAIT_MINUTES`(서버 대기 한도, 기본 90), `MAX_MODEL_LEN`(기본 32768), `GPU_MEMORY`(기본 0.90).

대상 모델은 추론 과정을 포함해 16384토큰까지 쓰며, temperature 0.6으로 3회 반복한다. 추론형 Qwen 모델은 temperature 0에서 같은 말을 반복할 수 있기 때문이다. 두 대상 모델의 설정은 같다. 고정 답안은 1회만 채점한다.

## 해석

실행 전에 정한 기준이며, 근거가 쌓이면 조정한다.

- 강한 모델의 평균이 약한 모델보다 높고, 두 모델 모두 고정 답안보다 높아야 한다.
- 고정 답안의 평균이 3점을 넘으면 어떤 채점 항목이 점수를 줬는지 확인하고 rubric을 고친다.
- 두 모델이 모두 9점 이상이거나 모두 3점 이하인 문항은 난이도와 채점 기준을 검토한다.
- 15문항의 차이는 통계적 결론으로 쓰지 않는다. 문항별 채점 이유를 사람이 읽고 확인한다.
