# Sürüş çekirdeği

[Kanıt](evidence.py) · [Maskeler](mask_link.py) · [BEV](surround.py) · [Koridor](mapfree.py) · [Işık](heads.py) · [M03](intent_json.py)

[Dünya modeli](future_world.py), [üst başlıklar](options_head.py) ve [seçici](astra_policy.py) birlikte çalışır. [M11](policy_core/ppo_cvar.py) ve [M12](policy_core/residual.py) doğrudan bu kaynak ağacından yüklenir.

[Yanal](dynamics.py) ve [boyuna](longitudinal.py) hesapların [VCU isteğine](vcu.py) dönüşümünü [sürekli takip](../scripts/trajectory_tracker.py) ve [M15 teslimi](../scripts/m15_bridge.py) ile inceleyin. Eski tek müdahale ve pedal tezgâhı sonuçları [ayrı kayıtlardır](../reports/README.md).
