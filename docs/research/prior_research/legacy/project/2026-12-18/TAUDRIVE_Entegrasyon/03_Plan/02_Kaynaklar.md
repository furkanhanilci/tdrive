# Kaynaklar ve sürüm yönetimi

Aşağıdaki 19 kayıt, temel uygulama ve karşılaştırma kaynaklarını sabitler. İki NAVSIM sürümü ayrı kayıtlıdır. Kaynak kimliği model ağırlığının sürümünü sabitlemez. Bağlantılar kaynak incelemesi içindir. İndirme, lisans uygunluğu, bağımlılık çözümü ve örnek çalıştırma henüz bekliyor.

## Sabit sürümler

| Kaynak | Git kimliği | Hedef |
|---|---|---|
| [Qwen-Drive-1.0](https://github.com/QwenLM/Qwen-Drive-1.0/tree/28091c1532e869bc7aee91fc0aef6b3e6fd0b2e0) | 28091c1532e8 | M03 ve M07 |
| [recogdrive](https://github.com/xiaomi-research/recogdrive/tree/5831ee83c7a6a40bf6919715b96b0e9ba2b48335) | 5831ee83c7a6 | M08 |
| [auto_e2e](https://github.com/autowarefoundation/auto_e2e/tree/bc7e27cdfaa961cbc6aabab8c75ea0304479e795) | bc7e27cdfaa9 | M04, M05, M18 ve N9 |
| [Bench2Drive](https://github.com/Thinklab-SJTU/Bench2Drive/tree/7ec25d1c9f7522d923ce5f3420986cef1cb2d956) | 7ec25d1c9f75 | CARLA 0.9.15 ve 0.0.4 değerlendirmesi |
| [Bench2Drive-Robust](https://github.com/Thinklab-SJTU/Bench2Drive-Robust/tree/ae1b5867324710bf0574cba797062280d9d97105) | ae1b58673247 | E9 ve E17 |
| [UniAD](https://github.com/OpenDriveLab/UniAD/tree/609ee083ea51c3521c323f1279dfc4cee0e60467) | 609ee083ea51 | Gerçek veri için aday algı omurgası |
| [acados](https://github.com/acados/acados/tree/7d43f571d8ea7488821bfa78b6110eba575d005e) | 7d43f571d8ea | Dinamik kontrol |
| [Bench2DriveZoo](https://github.com/Thinklab-SJTU/Bench2DriveZoo/tree/d9caa0af805ec3c435533aa268e2723d80c20017) | d9caa0af805e | M02 CARLA ve C10 |
| [simlingo](https://github.com/RenzKa/simlingo/tree/743b243afd6cf5ff51b9fa1f8cac86f22d569684) | 743b243afd6c | C9 |
| [autoware_universe](https://github.com/autowarefoundation/autoware_universe/tree/5f8fccaaf85d7aed68c723a7d6b566dff6d49c99) | 5f8fccaaf85d | Işık ve komut geçidi örneği |
| [rl](https://github.com/pytorch/rl/tree/a711ef99d29f31ce6bc49ce5da499ddd87b4b1f8) | a711ef99d29f | M11 PPO |
| [tensordict](https://github.com/pytorch/tensordict/tree/4a877a258392dcf12aa45ebbe3819070c7daa83e) | 4a877a258392 | Eylem ve rollout sözleşmesi |
| [Safe-Policy-Optimization](https://github.com/PKU-Alignment/Safe-Policy-Optimization/tree/8d0fa763b5e9091db8bed502b7efe76f81b1d263) | 8d0fa763b5e9 | Ortalama maliyet kıyası |
| [stable-baselines3](https://github.com/DLR-RM/stable-baselines3/tree/0cdcd200deef06b9ad0af72f6ddfb07c06c6df39) | 0cdcd200deef | PPO kıyası |
| [stable-baselines3-contrib](https://github.com/Stable-Baselines-Team/stable-baselines3-contrib/tree/a8af63682070df0bda9707400b2e971055600910) | a8af63682070 | Ayrık veya recurrent kıyas |
| [kitscenes](https://github.com/KIT-MRT/kitscenes/tree/7765cdec5490894266070ab46e23724b58b3da42) | 7765cdec5490 | N9 doğal protokol |
| [alpasim](https://github.com/NVlabs/alpasim/tree/affc2eab209fa43bdfa2f26c0f8d437922d78a68) | affc2eab209f | E15 koşullu aktarım |
| [navsim_v1.1](https://github.com/autonomousvision/navsim/tree/3e8291bfa89ff247231e0227778840cd0a036896) | 3e8291bfa89f | PDMS |
| [navsim_v2.1.2](https://github.com/autonomousvision/navsim/tree/937cefc1b116f930990abea1c54185308a96029f) | 937cefc1b116 | EPDMS |

## Alım ve kabul sırası

1. Boş bir çalışma dizininde önce bir depoyu al. Kilit dosyası [source_pins.json](../05_Sablonlar/source_pins.json) ile aşağıdaki betik aynı adları kullanır.
2. İlgili commit içindeki README ve ortam dosyalarını incele. CARLA istemcisi, algı, A, B, semantik, kontrol ve her benchmark için ayrı ortam kullan. Yerel CUDA veya Python varsayımı yapma.
3. İlgili model kartından lisans, revizyon ve kullanılan ağırlık dosyalarını kaydet. Her dosyayı SHA-256 ile özetle. Veri ve kod izinlerini ayrıca belgeye bağla.
4. Önce yerel örnekle giriş, doğal çıktı ve çalıştırma komutunu sakla. Eksik veya fazladan parametre anahtarlarını açıklamadan ağırlığı kabul etme.
5. Aynı örneği adaptörle çalıştır. Kaynak ve adaptör arasındaki ilk ayrışmayı katman bazında belirle. Tam eşitliğin uygun olmadığı türlerde mutlak ve bağıl toleransı pilotta kaydet.
6. Kilitli ortamdan paket dökümü, model kartı, yama farkı ve örnek çıktının özeti ile tek bir manifest üret. Yeni kaynak sürümüne geçişi yeni deney say.

```bash
# Paket kökünde, henüz bulunmayan bir hedef dizine örnek kaynak alımı
python3 05_Sablonlar/checkout.py Qwen-Drive-1.0 ../tau-vendor
python3 05_Sablonlar/checkout.py recogdrive ../tau-vendor
python3 05_Sablonlar/checkout.py navsim_v1.1 ../tau-vendor
python3 05_Sablonlar/checkout.py navsim_v2.1.2 ../tau-vendor
```

Betiğin kapsamı tek depoyu alıp HEAD kimliğini karşılaştırmaktır. Alt modüller, LFS, paket kurulumu, veri ve ağırlık indirme ilgili deponun kurulum adımlarına tabidir.

## Ağırlıklar ve modeller

- [Qwen/Qwen-Drive-1.0-4B](https://huggingface.co/Qwen/Qwen-Drive-1.0-4B)
- [owl10/ReCogDrive-VLM-2B](https://huggingface.co/owl10/ReCogDrive-VLM-2B)
- [owl10/ReCogDrive-2B-RL](https://huggingface.co/owl10/ReCogDrive-2B-RL)
- [rethinklab/Bench2DriveZoo](https://huggingface.co/rethinklab/Bench2DriveZoo)
- [AutowareFoundation/traffic_light_classifier](https://huggingface.co/AutowareFoundation/traffic_light_classifier)
- [AutowareFoundation/auto_e2e](https://huggingface.co/AutowareFoundation/auto_e2e)
- [Qwen/Qwen3.5-27B](https://huggingface.co/Qwen/Qwen3.5-27B)
- [Qwen/Qwen3.8-27B](https://huggingface.co/Qwen/Qwen3.8-27B)

Ana akışta Qwen-Drive planner-rl, ReCogDrive 2B RL ve CARLA için UniAD-Tiny hedeflenir. SFT/IL ve Base kıyaslarında her ağırlığın kendi yapılandırmasını kullan. Büyük VLM sürümleri E11 için kaynak model adayıdır. AutoE2E temel checkpoint’i hazır bir M05 kompakt model olarak kabul edilmez.

## Kaynak kodunda başlangıç noktaları

### A model ve veri sözleşmesi

- [QwenLM/Qwen-Drive-1.0 · data.md](https://github.com/QwenLM/Qwen-Drive-1.0/blob/28091c1532e869bc7aee91fc0aef6b3e6fd0b2e0/docs/data.md)
- [QwenLM/Qwen-Drive-1.0 · model.md](https://github.com/QwenLM/Qwen-Drive-1.0/blob/28091c1532e869bc7aee91fc0aef6b3e6fd0b2e0/docs/model.md)
- [QwenLM/Qwen-Drive-1.0 · perception.md](https://github.com/QwenLM/Qwen-Drive-1.0/blob/28091c1532e869bc7aee91fc0aef6b3e6fd0b2e0/docs/perception.md)

### B ajan, özellik ve planner

- [xiaomi-research/recogdrive · recogdrive_agent.py](https://github.com/xiaomi-research/recogdrive/blob/5831ee83c7a6a40bf6919715b96b0e9ba2b48335/navsim/agents/recogdrive/recogdrive_agent.py)
- [xiaomi-research/recogdrive · recogdrive_features.py](https://github.com/xiaomi-research/recogdrive/blob/5831ee83c7a6a40bf6919715b96b0e9ba2b48335/navsim/agents/recogdrive/recogdrive_features.py)
- [xiaomi-research/recogdrive · recogdrive_diffusion_planner.py](https://github.com/xiaomi-research/recogdrive/blob/5831ee83c7a6a40bf6919715b96b0e9ba2b48335/navsim/agents/recogdrive/recogdrive_diffusion_planner.py)
- [xiaomi-research/recogdrive · recogdrive_agent.yaml](https://github.com/xiaomi-research/recogdrive/blob/5831ee83c7a6a40bf6919715b96b0e9ba2b48335/navsim/planning/script/config/common/agent/recogdrive_agent.yaml)

### Algı dışa aktarımı ve ışık

- [Thinklab-SJTU/Bench2DriveZoo · uniad_e2e.py](https://github.com/Thinklab-SJTU/Bench2DriveZoo/blob/d9caa0af805ec3c435533aa268e2723d80c20017/mmcv/models/detectors/uniad_e2e.py)
- [Thinklab-SJTU/Bench2DriveZoo · uniad_b2d_agent.py](https://github.com/Thinklab-SJTU/Bench2DriveZoo/blob/d9caa0af805ec3c435533aa268e2723d80c20017/team_code/uniad_b2d_agent.py)
- [Thinklab-SJTU/Bench2DriveZoo · tiny_e2e_b2d.py](https://github.com/Thinklab-SJTU/Bench2DriveZoo/blob/d9caa0af805ec3c435533aa268e2723d80c20017/adzoo/uniad/configs/stage2_e2e/tiny_e2e_b2d.py)
- [autowarefoundation/autoware_universe · README.md](https://github.com/autowarefoundation/autoware_universe/blob/5f8fccaaf85d7aed68c723a7d6b566dff6d49c99/perception/autoware_traffic_light_classifier/README.md)

### Semantik, eğitim, açıklama ve eklenti

- [autowarefoundation/auto_e2e · reasoning_taxonomy.py](https://github.com/autowarefoundation/auto_e2e/blob/bc7e27cdfaa961cbc6aabab8c75ea0304479e795/Model/model_components/reasoning/reasoning_taxonomy.py)
- [autowarefoundation/auto_e2e · horizon_reasoning_head.py](https://github.com/autowarefoundation/auto_e2e/blob/bc7e27cdfaa961cbc6aabab8c75ea0304479e795/Model/model_components/reasoning/horizon_reasoning_head.py)
- [autowarefoundation/auto_e2e · reasoning_coupling.py](https://github.com/autowarefoundation/auto_e2e/blob/bc7e27cdfaa961cbc6aabab8c75ea0304479e795/Model/model_components/trajectory_planning/reasoning_coupling.py)
- [autowarefoundation/auto_e2e · faithfulness.py](https://github.com/autowarefoundation/auto_e2e/blob/bc7e27cdfaa961cbc6aabab8c75ea0304479e795/Model/evaluation/faithfulness.py)
- [autowarefoundation/auto_e2e · README.md](https://github.com/autowarefoundation/auto_e2e/blob/bc7e27cdfaa961cbc6aabab8c75ea0304479e795/Model/README.md)
- [autowarefoundation/auto_e2e · teacher_client.py](https://github.com/autowarefoundation/auto_e2e/blob/bc7e27cdfaa961cbc6aabab8c75ea0304479e795/Model/data_processing/reasoning_label_generation/teacher_client.py)
- [autowarefoundation/auto_e2e · control_rollout.py](https://github.com/autowarefoundation/auto_e2e/blob/bc7e27cdfaa961cbc6aabab8c75ea0304479e795/Model/training/losses/control_rollout.py)
- [autowarefoundation/auto_e2e · README.md](https://github.com/autowarefoundation/auto_e2e/blob/bc7e27cdfaa961cbc6aabab8c75ea0304479e795/Model/speed_benchmark/README.md)
- [autowarefoundation/auto_e2e · README.md](https://github.com/autowarefoundation/auto_e2e/blob/bc7e27cdfaa961cbc6aabab8c75ea0304479e795/Model/plugins/alpasim_driver/README.md)

### Kontrol ve değerlendirme

- [docs.acados.org / index.html](https://docs.acados.org/python_interface/index.html)
- [carla.readthedocs.io / ](https://carla.readthedocs.io/en/0.9.15/adv_synchrony_timestep/)
- [rlabbe/filterpy · kalman_filter.py](https://github.com/rlabbe/filterpy/blob/582885dd9e01c2784a5786b02fb527b46f090370/filterpy/kalman/kalman_filter.py)
- [autowarefoundation.github.io / ](https://autowarefoundation.github.io/autoware_universe/main/control/autoware_vehicle_cmd_gate/)
- [acados/acados · acados_settings.py](https://github.com/acados/acados/blob/7d43f571d8ea7488821bfa78b6110eba575d005e/examples/acados_python/race_cars/acados_settings.py)
- [autonomousvision/navsim · metrics.md](https://github.com/autonomousvision/navsim/blob/937cefc1b116f930990abea1c54185308a96029f/docs/metrics.md)
- [Thinklab-SJTU/Bench2Drive · v004_update.md](https://github.com/Thinklab-SJTU/Bench2Drive/blob/7ec25d1c9f7522d923ce5f3420986cef1cb2d956/docs/v004_update.md)
- [Thinklab-SJTU/Bench2Drive-Robust · README.md](https://github.com/Thinklab-SJTU/Bench2Drive-Robust/blob/ae1b5867324710bf0574cba797062280d9d97105/README.md)

### Ek bağımlılıklar ve referanslar

- [pydantic/pydantic](https://github.com/pydantic/pydantic)
- [scipy/scipy](https://github.com/scipy/scipy)
- [pytorch/pytorch](https://github.com/pytorch/pytorch)
- [scikit-learn/scikit-learn](https://github.com/scikit-learn/scikit-learn)
- [gitlab.lrz.de / commonroad-drivability-checker](https://gitlab.lrz.de/tum-cps/commonroad-drivability-checker)
- [yingchengyang/CPPO](https://github.com/yingchengyang/CPPO)
- [casadi/casadi](https://github.com/casadi/casadi)
- [carla-simulator/carla](https://github.com/carla-simulator/carla)
- [docs.python.org / multiprocessing.html](https://docs.python.org/3/library/multiprocessing.html)
- [apache/arrow](https://github.com/apache/arrow)
- [pytorch/captum](https://github.com/pytorch/captum)
- [autonomousvision/CaRL](https://github.com/autonomousvision/CaRL)
- [zhejz/carla-roach](https://github.com/zhejz/carla-roach)

### Yöntem ve literatür başlangıçları

- [doi.org / INFOCOM48880.2022.9796958](https://doi.org/10.1109/INFOCOM48880.2022.9796958)
- [arxiv.org / 2209.05487](https://arxiv.org/abs/2209.05487)
- [arxiv.org / 2403.07101](https://arxiv.org/abs/2403.07101)
- [proceedings.mlr.press / ross11a.html](https://proceedings.mlr.press/v15/ross11a.html)
- [jmlr.org / 15-636.html](https://jmlr.org/papers/v18/15-636.html)
- [wkui.github.io / AoI_centric_scheduling-ADS.pdf](https://wkui.github.io/AoI_centric_scheduling-ADS.pdf)
- [ieeexplore.ieee.org / ](https://ieeexplore.ieee.org/document/11044491/)
- [proceedings.mlr.press / guo17a.html](https://proceedings.mlr.press/v70/guo17a.html)
- [docs.pytorch.org / torchrl.objectives.ClipPPOLoss.html](https://docs.pytorch.org/rl/stable/reference/generated/torchrl.objectives.ClipPPOLoss.html)
- [arxiv.org / 1406.3339](https://arxiv.org/abs/1406.3339)
- [safe-policy-optimization.readthedocs.io / lag.html](https://safe-policy-optimization.readthedocs.io/en/latest/algorithms/lag.html)
- [proceedings.mlr.press / achiam17a.html](https://proceedings.mlr.press/v70/achiam17a.html)
- [arxiv.org / 1812.03201](https://arxiv.org/abs/1812.03201)
- [arxiv.org / 1812.05506](https://arxiv.org/abs/1812.05506)
- [arxiv.org / 2609.00111](https://arxiv.org/abs/2609.00111)
- [arxiv.org / 2503.09594](https://arxiv.org/abs/2503.09594)
- [arxiv.org / 2610.30953](https://arxiv.org/abs/2610.30953)
- [arxiv.org / 2605.10744](https://arxiv.org/abs/2605.10744)

## E18 · Mimari karşılaştırma akışı

| ID | Sistem | Entegrasyon kontrolü |
| --- | --- | --- |
| C1 | BehaviorAgent | Simülatör ayrıcalıklarını kaydet |
| AW | Autoware Classic | Tam sistemi ve harita köprüsünü yükle |
| TF | TransFuser | Sensör dizilimi ve ağırlıkları sınama |
| C10 | UniAD | Özgün planlama başlığını koru |
| VAD | VAD | Vektör harita girdilerini doğrula |
| AE | AutoE2E | Etkin başlık ve zaman ızgarasını denetle |
| C9 | SimLingo | Yol yoksa doğal komutu koru |
| C4 | Qwen-Drive | Akış örneklerini seçimden önce al |
| C5 | ReCogDrive | Difüzyon örneklerini seçimden önce al |
| C8 | τDRIVE | M13, M22 ve M15’i ayrı kaydet |

[E18 • G31–G45](06_Deneyler.md)
