# Deney girişleri

[Kurulum ve sıra](../ASTRA_RUNBOOK.md). Ortam için env, çevrimdışı derleme için world_memory.py ve adapt_options.py. Birincil deney [live_tick.py](live_tick.py) ile başlar.

[resident_probe.py](resident_probe.py) üç süreç açar. astra_bench.py algı ve M26, astra_flow.py Qwen-Drive, astra_intern.py InternVL ve DiT çalıştırır. [policy_replay.py](policy_replay.py) CPU kararını hesaplar. [audit_tick.py](audit_tick.py) geri okumayı inceler. [actuator_replay.py](actuator_replay.py) yalnız fizik tezgâhıdır.

run.py ve matrix.py eski kıyas altyapısıdır. Bu komutların çıktıları V4 sürüş kanıtına girmez.
