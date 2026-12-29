# Çekirdek

[Algı](vision.py) ve [ego hareketi](evidence.py) → [maske eşleştirme](mask_link.py), [BEV](surround.py), [yol](mapfree.py), [ışık](heads.py) ve [M03 şeması](intent_json.py).

[Aktör tepkisi](future_world.py) ile [aday seçimi](astra_policy.py), [üst başlık](options_head.py) ve [karşı olgular](scoring.py). [Yanal](dynamics.py) ve [boyuna](longitudinal.py) izleme → [pedal](release.py) → [yetki](guardian.py) → [tek yazıcı](writer.py).

decision.py ve planner.py tarihsel kıyas yollarıdır. V4 müdahalesi bu sürücüleri çağırmaz. [Yetki sınırları](../docs/audit/FULL_MODULE_AUDIT.md).
