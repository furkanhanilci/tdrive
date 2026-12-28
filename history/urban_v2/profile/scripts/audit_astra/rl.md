## 3.2 · Kayıt kökeni ve kilitli veri

### Araştırma ve kapsam

[TEST] Bağlayıcı yerel kural `configs/protocol.json:1` kayıt kökenini grup sayıyor. [TorchRL ardışık veri sözleşmesi](https://docs.pytorch.org/rl/stable/reference/data_layout.html) bölüm başını açık işaretliyor. Bu iki ayrımı ayrı sınadım. Bir logun farklı klipleri, birbirinden farklı örnek kimlikleri taşıyabilir.

### Araçlar ve sonuçlar

[TEST] Aşağıdaki üç bölümün ortak tekrarı tdrive kökünde çalışır. CPU değerlendirmesinde ağırlıklar sabittir. Yeniden eğitim, seçim, kalibrasyon uyarlaması yapılmaz.

```bash
PYTHONPATH=src:. OMP_NUM_THREADS=2 .venv/bin/python -u scripts/audit_astra/rl_verify.py
bash scripts/audit_astra/check.sh tests/audit_astra/test_rl_replay.py
```

İlk grup `scripts/audit_astra/rl_tests.txt` son satırında 185 geçti. İkinci grup `scripts/audit_astra/rl_suite.txt` son satırında 187 geçti, 54 uyarı ve 59 geçen alt test var. 174 eski test ve 13 yeni parametreli vaka. Tam değişiklikler `scripts/audit_astra/rl.patch` içinde. Aşağıda E4 = `experiments/e4_e5_real_navsim_semantics.py`, E6 = `experiments/e6_real_navsim_cvar_ppo.py`, S = `experiments/e6_cvar_ppo_training.py`, R = `scripts/audit_astra/rl_validated.txt`, U = `tests/audit_astra/test_rl_replay.py`.

### Kanıt kartları

* D32-1 · CRITICAL [FIX] Proje özeli. R:1, `experiments/faz0_lock_protocol.py:81–116`. 62 SHA-256 dosya özeti eşleşti. 50.895 farklı kare tokeni içinde ayrımlar arası kesişim 0. Buna karşılık eğitim ile test arasında 2021.05.12.23.36.44_veh-35, 2021.06.09.17.23.18_veh-38 ve 2021.07.16.18.06.21_veh-38 ortak. Eğitim ile doğrulama arasında 2021.06.09.14.58.55_veh-35 ve 2021.10.11.02.57.41_veh-50, kalibrasyon ile eğitim arasında 2021.06.28.16.29.11_veh-38 ortak. Grup üretimindeki güncel varsayılan, mevcut kilitli dosyanın doğruluğunu kanıtlamıyor. E4:280–289 ve E6:349–358 artık ortak oturumda eğitimi reddediyor. U:89–98 iki girişte de bunu doğruladı. Eski skorlar bağımsız dış doğrulama sayılamaz. Dondurulmuş veriye dokunulmadı. Yeni geliştirme protokolünde test kökenleri geliştirmeden çıkarılmalı. Harita/rota bağımsızlığı ayrıca gösterilmeli.
* D32-2 · HIGH [FIX] Evrensel standart. E4:158–176 ve E6:79–106. Eksik logda sessiz devam ve sabit payda yerine protokol kilidi, dosya özeti, tekrarlı ad ve içerik kontrolü yapılıyor. U:73–85 eksik dosya ve değiştirilmiş manifesti reddediyor. Bu kontroller kilit dosyasının kendisini güven kökü alıyor.
* D32-3 · HIGH [INFRA] Proje özeli. E4:35–37,360–364 ve E6:42–43. Mutlak proje ve veri dizinleri modül kökü ve yapılandırmaya taşındı. Varsayılan CUDA aygıtını bekleyen süre ölçümü seçilen aygıtı bekliyor. CPU tekrarı tamamlandı. Tek toplu çağrı süresinin sahneye bölünmesi canlı gecikme kanıtı sağlamaz. GPU zamanlama düzeltmesinin sayısal farkı ölçülmedi.
* D32-4 · CRITICAL [VETO] Proje özeli. R:19–20 ile `outputs/figures/G12.csv:11–13`. Diskteki M11 dosyasında best_seed_idx=0, seed_cvar_90=[88.8481,134.6338,166.9667]. Bunlar test sütunuyla birebir aynı. E6:447–473 artık doğrulamadan seçim yapıp val_seed_cvar_90 ve selection_split kaydediyor. Eski dosyada ikisi de yok. Hangi programın seçtiğini bu eşleşmeden kesinleştiremeyiz. Testten bağımsız seçim kanıtı eksik. `workers/taudrive_carla_server.py:359–367` bu ağırlıkları yüklediğinden özgünlük ve yayıma uygunluk onayı verilmedi.

## 4.2 · Risk politikası ve zamansal nedensellik

### Araştırma ve kapsam

[TorchRL dizi eğitimi](https://docs.pytorch.org/rl/main/tutorials/recurrent_sequence_training.html) örneğindeki bölüm sınırı testi genişletildi. Karar öncesi gizli durumla önem oranı, gelecekteki maliyetin görünür olduğu ilk kare ve geri yayılım ayrıca sınandı.

### Araçlar ve sonuçlar

[TEST] U:15–51 iki bölümde GRU sıfırlama, bölüm içinde bellek, eylemin tekrar log olasılığı, sonlu ve sıfırdan farklı tekrarlayan ağırlık gradyanı ve kuyruk hedefini sınar. R:21–29 ve `outputs/figures/audit_astra/rl_replay.csv` 797 bölüm × 3 ağırlık × 2 geri bildirim zamanı içerir. Tekrarlanan bölümler bağımsız yeni yolculuk sayılmadı.

### Kanıt kartları

* R42-1 · CRITICAL [FIX] Proje özeli. Önceki `scripts/audit_astra/rl_e6_real_navsim_cvar_ppo.before:103,162–170,244,267` içinde gelecekteki uzman hızı t+4 maliyetine girip `prev_c = min(1.0, c / 5.0)` üzerinden t+1 kararına taşınıyordu. 2 Hz'de 1,5 saniye erken bilgi. E6:112,144,171–179,254–279 maliyeti t+4 anında görünür yapıyor. Çarpışma vekili sadece mevcut gözleme dayandığından önceki adım geri bildirimi korunuyor. U:15–27 maliyet müdahalesinde ilk dört girdinin aynı kaldığını ve 5. girdinin 0,8 olduğunu doğruladı. Sabit modellerde toplu tekrar eski zamanlama ile CVaR90 136,8165, düzeltilmiş zamanlama ile 136,8177. İkisinde ilerleme %78,4467. Bu küçük fark yeniden eğitim etkisini ölçmüyor.
* R42-2 · HIGH [FIX] Evrensel standart. E6:254–261,330,405–419 ve `src/taudrive/policy/ppo_cvar.py:294–308` gizli durumu ve eşik üstü kuyruk hedefini gerçekten bağlıyor. Sentetik S yolunda gizli durum, bölüm bayrağı ve tail_values eksikti. S:80,125–127,189–191,250 üç değeri de saklıyor. U:30–50 aynı politika tekrarında iki kaynağı doğruladı. GRU adım öncesi durumları detach edildiği için zaman boyunca birden fazla adımın gradyanı yayılmıyor. [METHOD] Çok adımlı geri yayılım ayrı deney gerektirir.
* R42-3 · HIGH [INFRA] Proje özeli. S:44–45 ile E6:44–45 aynı T08 ve G10/G12/G24/G29 hedeflerini kullanıyordu. Sentetik üretimi outputs/synthetic altına ayırdım. Tarihsel dosyaların üzerine yazılmadı.
* R42-4 · HIGH [REVIEW] Proje özeli. E6:90–98,154–204,206–212,265–271. Sabit altı hız/ofset şablonu, aktör etiketlerinden türetilen iki özellik dizisi ve statik ileri izdüşüm kullanılıyor. Gelecek aktör hareketi izlenmiyor. Sekiz boyutlu artığın yalnız ilk bileşeni ödül ve maliyete giriyor. Fren etkisi vekil maliyeti doğrudan azaltıyor, çarpışma etiketini aynı adımda değiştirmiyor. G29'daki M12 kazancı fiziksel çarpışma önleme kanıtı olamaz. Yeni ortam ve ödül tanımı Ekip 10'a devredildi.
* R42-5 · HIGH [METRIC] Proje özeli. `outputs/figures/G29.csv:2–4` GRU çıkarma farkı −0,1794, iddia çıkarma +1,1393, artık çıkarma +8,434. 2.391 eşleşme içinde aynı 797 bölüm üç kez sayılıyor. E6:609–628 artık önce seed, sonra oturum ortalaması alıp oturumu 2.000 tekrarla örnekliyor. Eski güven aralıkları korunmuş tarihsel kayıtlardır. Yeni eğitim ve ablasyon yürütülmedi.
* R42-6 · HIGH [METHOD] Proje özeli. E6:374–380,405–411 ve `outputs/figures/G10.csv:254–337` ile gerçek 28 iterasyon × 48 bölüm × 12 adım, 3 güncelleme, Adam 0,0025. λ üst sınırı 2,0 bütün 84 kayıtta aktif. Son ortalama maliyetler 15,091 / 8,4088 / 8,308, bütçe 2,5. Öğrenilmiş çarpanın riske uyarlanabildiği ileri sürülemez. Geliştirmede η, kuyruk örnek sayısı, kısıt ihlali ve doygunluk süresi kaydedilmeli. Ağırlık değiştirilmedi.

## 6.3 · Belirsizlik, kuyruk ve negatif kontrol

### Araştırma ve kapsam

[Rockafellar ve Uryasev](https://sites.math.washington.edu/~rtr/papers/rtr187-CVaR2.pdf) ayrık olasılık kütlesinde kuyruk hesabı, [2024 ECE analizi](https://arxiv.org/abs/2405.15709) eşit genişlik ve eşit kütle duyarlılığı için kullanıldı.

### Araçlar ve sonuçlar

[METRIC] R:2–18, `outputs/figures/audit_astra/rl_calibration.csv` ve `rl_calibration.png` beş ufku ayrı verir. PNG fiziksel çözünürlük etiketi 299,9994 DPI, 300 DPI dışa aktarımın piksel/metre yuvarlaması. 12 kayıt, 1.610 sahne, 8.050 üst sınıf doğruluğu gözlemi. NLL ve Brier ikili doğruluk olayı içindir. ACE10 burada aynı olay için eşit sayıda örnekli 10 kümenin ağırlıklı mutlak farkıdır.

### Kanıt kartları

* U63-1 · HIGH [METRIC] Evrensel standart. E6:66–74 ve S:210–214. [0,10] için doğrusal %90 kantili 9 alınırsa amaç 59, ampirik minimum 10. Ters ampirik CDF kullanıldı. U:53–61 kesirli kuyruk, boş, NaN ve sonsuz örnekleri doğrular. R:30–32 birim üstel maliyette 1.000 tekrarda örnek büyüklüğü 48 / 797 / 2.391 için sapma −0,0702 / −0,00016 / −0,00062 ve standart sapma 0,6200 / 0,1534 / 0,0915. Bu dağılım duyarlılık örneğidir.
* U63-2 · HIGH [METRIC] Proje özeli. `outputs/figures/G24.csv:2–6` aynı sıfır eşiğine beş farklı olasılık veriyor. E6:573–580 ve S:377 sağdan arama ile eşit maliyetleri birleştiriyor. E6 her ham maliyeti kaydediyor. Eski eğri yeniden eğitilmedi.
* U63-3 · HIGH [ARBITRATE] Proje özeli. G12:11–13 seed CVaR ortalaması 130,1495, `outputs/tables/T08_risk.csv:5` havuzlanmış 138,7023 ve ilerleme %85,78. E6:482–486 dağılımları önce birleştiriyor. R:21–29 güncel CPU toplu değerlendirmesi ikisini de üretmedi. Güncel aday oluşturma ve sabit ağırlıklarla geçmiş deney eşdeğerliği kanıtlanamadı. 130,1 eşiğini havuzlanmış skorla karşılaştırmak geçersiz.
* U63-4 · HIGH [REVIEW] Proje özeli. E4:108–153,179–182,303–305,344–349,380–396. Girdi mevcut ve geçmiş GT kutuları ile ego hareketi. Ölçekleme eğitim, seçim doğrulama, Platt kalibrasyon ayrımında. Ham makro F1 ufuklarda 0,5649 / 0,5578 / 0,5413 / 0,5114 / 0,4897. Sadece ufku kaydırınca ortalama 0,5281. T07:4'te 0,1586 sonucunun nedeni hem sahneyi hem ufku karıştıran kontrol. E4:463,616,621 açıklaması düzeltildi. Zaman özgüllüğü kanıtlanmadı.
* U63-5 · MEDIUM [METRIC] SOTA testi. R:7–18 ham → Platt ECE10 0,092225 → 0,034962, Brier 0,202404 → 0,194516, NLL 0,595615 → 0,567206, ACE10 0,092225 → 0,035585. Platt ECE30 0,039626. 0 s → 4 s Brier 0,186105 → 0,209451. Bu kalibrasyon doğru sınıfı tahmin etme olayıyla sınırlı. Çarpışma riskine aktarılamaz.
* U63-6 · CRITICAL [VETO] Proje özeli. R:5 ve `outputs/figures/G18.csv:7,12,17,22`. CONTRADICTED → SUPPORTED 43/506 yani %8,50. UNKNOWN, STALE ve CONFLICT için ayrı ayrı 0/322. E4:251–269 bir alt grupta model, diğerinde doğru sınıfı doğrudan kanıt yapıyor. Bu oran doğal sürüşte yanlış kabul olasılığı veya M22 yetki sayacı değildir.
