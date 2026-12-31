# Yürütme ve sınamalar

[Çalışma kılavuzu](../ASTRA_RUNBOOK.md) ve [açık işler](../DURUM.md) geçerlidir. [Kısa kesit seçimi](run_antigravity.py) → [sürüş](continuous_smoke.py) → [işçiler](continuous_runtime.py) → [karar](continuous_policy.py) → [takip](trajectory_tracker.py) → [M15](m15_bridge.py). [Kayıt istatistikleri](eval_stats.py) ayrı değerlendirilir.

[live_tick.py](live_tick.py) tek müdahale, [policy_replay.py](policy_replay.py) yazıcısız tekrar, [actuator_replay.py](actuator_replay.py) fizik tezgâhıdır. Bunların sayıları sürekli sürüşle toplanmaz. Uyarlama betikleri yerel ağırlıklara yazabileceğinden rutin doğrulamada çalıştırılmaz.
