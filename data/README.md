# Данни

```text
data/
  website_classification/
    raw/                          README.md; оригиналният CSV е само локално
    raw_sample/                   малка извадка от оригинала, за да се вижда структурата
    generated/                    синтетичният клас Prohibited, генериран с LLM
    processed/                    train / validation / test, готови за модела
```

| Слой | В git | Правило |
|---|---|---|
| `raw/` | само README | оригиналът не се редактира; виж [`raw/README.md`](website_classification/raw/README.md) |
| `raw_sample/` | да | редове от оригинала без промени, само за илюстрация |
| `generated/` | да | с колона `is_synthetic`, промптовете са версионирани |
| `processed/` | не | генерира се само от скрипт с фиксиран seed |
