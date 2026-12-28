from metrics import table,BASE,csv
T=BASE/'tables'
def load(name):
    with (T/(name+'.csv')).open() as f:return list(csv.DictReader(f))
def citations():
    records=[]
    perf={r['metric']:r for r in load('01_timing')}
    legacy=load('01_frozen_models')
    def add(phase,part,source,url,idea,decision,file,scope='',size='',gpu=''):
        if scope in perf:p=[perf[scope][k] for k in ('ms50','ms95','ms99')]
        elif scope in ('Qwen','DiT'):
            r=legacy[0 if scope=='Qwen' else 2]
            p=[r[k] for k in ['latency50','latency95','latency99']]
        else:p=['']*3
        records.append(dict(phase=phase,module=part,source=source,url=url,method=idea,decision=decision,file=file,
                       measurement=scope,bytes=size,VRAM_MiB=gpu,ms50=p[0],ms95=p[1],ms99=p[2]))
    car='https://carla.readthedocs.io/en/0.9.15/'
    ar='https://arxiv.org/abs/'
    gh='https://github.com/'
    au='https://autowarefoundation.github.io/autoware_universe/main/'
    add(1,'M00/01','CARLA zaman',''.join([car,'adv_synchrony_timestep/']),'Tek tick üreticisi, zaman damgası ve fizik alt adımları','50 ms çevrim, 10 ms alt adım. Görüntü ile radar aynı fizik karesinden. Grafik çökmesi sonrası dünya tam yenilenmedi.','world_setup.py, phase1.py')
    add(1,'Protokol','Bench2Drive',ar+'2406.03877','Kısa beceri sınavları','Olayları ayırdık. Karşılaştırma yerel sekiz olayla sınırlı.','suite.py')
    add(1,'Geçerlilik','Comfortably Stuck',ar+'2610.21741','Duran politikaların puanlamada yarattığı yanlılık','Bekleme, hedefe yakın kare, gerçek hız, bitiş ve zaman aşımı ayrı.','metrics.py, baseline.py')
    add(1,'Genelleme','Fail2Drive',ar+'2604.08535','Dağılım kaymasını kapalı çevrimde ölçme','Town03, Town05 ve Town10HD yalnız açık yol. Aktarımın tüm olaylarda başarısı gösterilmedi.','external.py, external3.py')
    add(2,'M14 yanal','TUM-CONTROL',gh+'TUM-AVS/TUM-CONTROL','Dinamik modelle ileri kestirim','Derlenmiş tek iz fonksiyonu, 23 direksiyon açısı, 24 adım. Tam NMPC çözümü iddiası yok.','dynamic.py, profile/outputs/v2/compiled/steer.so','',65688,'CPU')
    add(2,'M14 yanal','TUM Tube MPC','https://mod-control.readthedocs.io/en/latest/software/control/TMPC.html','Belirsizlik altında tüp ve kısıt tasarımı','Belirsizlik kümesi tanılanmadığı için tüp güvencesi verilmedi. Birleşik kuvvet kontrolü ayrı.','bridge.py')
    add(2,'M14 duruş','Ayrık bisiklet',ar+'2011.09612','Düşük hızda sayısal kararlılık','Duruşta bölme yerine ileri geometrik referans. Makaledeki model bütünüyle aktarılmadı.','dynamic.py')
    add(2,'Gaz ve fren','Autoware kalibrasyon',au+'vehicle/autoware_accel_brake_map_calibrator/','Veriye dayalı hız ve pedal hücreleri','Ayrı kalibrasyon ve doğrulama geçişleri. Gaz 6 m/s ve fren 4 m/s hücreleri zayıf. Tam RLS yerine eşleşen viteste sınırlı sapma kestirimi.','bench.py, identify.py, data/map.json')
    add(2,'Boyuna','Autoware boyuna',au+'control/autoware_pid_longitudinal_controller/','Eğim telafisi, duruş ve sürüş durumları','İleri besleme ve eğim telafisi kullanıldı. Fren komutuna konfor amaçlı gecikme eklenmedi.','dynamic.py')
    add(2,'Vites','PhysX 3.4',gh+'NVIDIAGameWorks/PhysX-3.4/blob/master/PhysX_3.4/Source/PhysXVehicle/src/PxVehicleUpdate.cpp','Otomatik vites ve kavrama geçişi','Nötrde kalkış ve vites geçişi ayrı. 24 geçiş, 16 alt adım ve 24 darbe deneyi. İlk ivme sorunu sürüyor.','shift.py, spool.py, resolution.py')
    add(2,'Yanal gecikme','Autoware MPC',au+'control/autoware_mpc_lateral_controller/','Eyleyici dinamiği ve gecikmeli direksiyon','Hız bazlı açı terslemesi ve açı hızı sınırı. Ayrı bir eyleyici gecikme eğrisi doğrulanmadı.','dynamic.py')
    add(3,'M02','CARLA sensörleri',car+'ref_sensors/','Sensör kare kimliği ve radyal hız','Ön RGB ve iki kırpma. Beş ek kamerada yalnız akış kontrolü. VRAM her bir algılayıcı sürecine ait.','vision.py, profile/scripts/v2/detect.py','gpu',14069355,414)
    add(3,'M02','RT-DETR',gh+'lyuwenyu/RT-DETR','Uçtan uca gerçek zamanlı tespit','Yayımlanan T4 TensorRT ölçümü A5000 üzerinde bu üç ölçeği doğrulamıyor. Ağırlık çalıştırılmadı.','vision.py')
    add(3,'M02','DEIMv2',gh+'Intellindust-AI-Lab/DEIMv2','Küçük ve büyük modeller','Uzak yaya için aday. Yerel eşli sonuç olmadan üstün kabul edilmedi.','vision.py')
    add(3,'MOT','ByteTrack',ar+'2110.06864','Düşük skorlu ilişkileri iz sürdürmede değerlendirme','Yeni iz ve devam için farklı eşikler, sınıflar arası bastırma, tekil atama. Tam ByteTrack uygulanmadı.','vision.py, vision_fix.py')
    add(3,'Radar','CenterFusion',ar+'2011.04841','Radar ve görsel nesne ilişkisi','Eğitimli füzyon başlığı yerine geometrik eşleştirme ve medyan Doppler. Eşleşmeyen tutarlı kümelere bilinmeyen sınıfı.','vision.py')
    add(3,'MOT denetimi','HOTA',ar+'2009.07736','Tespit ve kimlik başarısını ayırma','Sınıf çakışması ve zaman denetimi yaptık. Piksel etiketi ve HOTA sonucu yok.','audit.py')
    add(3,'Senaryo','ScenarioRunner',gh+'carla-simulator/scenario_runner/blob/master/srunner/scenarios/follow_leading_vehicle.py','Gerçekleşen duruş olayı','Ön araç duruşu ve kalkışı ayrı incelendi. Ek uyarımda ön araç 17. saniyede başlıyor.','drive.py, supplement.py')
    add(4,'M03','DriveVLM',ar+'2402.12289','Ağır semantik yol ile hızlı sürüş yolunu ayırma','Eski Qwen minibüs koşusunda 8/8 OPEN. Bu çıkış deney sürücüsünden çıkarıldı. Ölçüm eski 32 örneğe ait.','historical.py, replay.py','Qwen')
    add(4,'M04/M06','VLM-CASE',ar+'2607.05180','Bağlama göre koruma zarfı','Sabit UNKNOWN yerine iz, geçerlilik, kesişme, kör kenar. Epistemik olasılık kalibrasyonu yapılmadı.','bridge.py')
    add(4,'Örtülme','Autoware occlusion spot','https://autowarefoundation.github.io/autoware_universe/latest/planning/behavior_velocity_planner/autoware_behavior_velocity_occlusion_spot_module/','Görülmeyen bölgeden çıkabilecek yaya','Yan engel yanında görünürlük mesafesine bağlı frenleme ve şerit içi yanal referans. Tam doluluk haritası yok.','bridge.py')
    add(4,'M05','AutoE2E',gh+'autowarefoundation/auto_e2e','Kamera tabanlı sürüş temsili','Yerel donuk NAVSIM başlığı, dört adımlık geçmiş ve tehlike olasılığı. Yardımcı başlıklar mimariden çıkarıldı.','policy.py','m05_ms',9783973,'CPU')
    add(4,'M07/M08','ReCogDrive',gh+'xiaomi-research/recogdrive','Bağlama koşullu difüzyon','Önceki 15 çıkarımın yaşı yüksek. Çevrimiçi DiT ve Flow kullanılmadı.','historical.py','DiT')
    add(4,'M07/M08 ikamesi','DiffusionDrive',ar+'2411.15139','Adaylarla başlatılmış kısa denoising','15 arşiv kaydından dört sabit ivme yüzdeliği. Çevrimiçi gürültü giderme yok. Boyut JSON toplamı. Süre M11 içinde.','data/priors, policy.py','',48973,'CPU')
    add(4,'GTRS','GTRS',gh+'NVlabs/GTRS/blob/master/docs/gtrs_inference.md','Çoklu aday ve uzman seçimi','Yerel uzman yolları yalnız sayım üretti. Çevrimiçi uzman çıkarımı eklenmedi. Yararsızlığına ilişkin canlı kanıt yok.','policy.py')
    add(4,'M09–M12','CVaR-PPO','https://ijcai.org/proceedings/2022/510','Kuyruk riskine duyarlı politika','Yerel donuk GRU ile maskeli seçim, sürekli düzeltme. NAVSIM dışı risk garantisi yok. Zaman aday oluşturma ve M12 dahil.','policy.py','m11_ms',824879,'CPU')
    add(4,'Taktik','PDM',ar+'2306.07962','Kapalı çevrimde kural tabanlı seçimin gücü','İki saniyelik aday taraması, takip ve frenlenebilirlik sınırları. Üst model yalnız sınırların içinde öneri yapar.','dynamic.py')
    add(5,'Klasik yanal','Pure Pursuit','https://www.ri.cmu.edu/publications/implementation-of-the-pure-pursuit-path-tracking-algorithm/','İleri bakış geometrisi','Hıza bağlı ileri bakış, diğer kollarla aynı ters açı haritası.','dynamic.py')
    add(5,'Klasik boyuna','IDM','https://traffic-simulation.de/info/info_IDM.html','Hız ve göreli yaklaşmayla takip','İstenen zaman aralığı 1,15 s, duruş aralığı 2 m. Ortak acil fren kalkanı. Ayrı optimizasyon taraması yok.','dynamic.py')
    add(5,'Değerlendirme','nuPlan',gh+'motional/nuplan-devkit/blob/master/docs/metrics_description.md','İlerleme, çarpışma ve konforu birlikte izleme','Tek skor yok. Olay, bitiş ve süre ayrı.','metrics.py, evidence.py')
    add(5,'Tekrar','NAVSIM',ar+'2406.15349','Kayıtlı dünya ile karşılaştırma','Aynı karardaki değişim ve ayrışan kapalı çevrim sonuçları ayrı.','replay.py, perception_replay.py')
    add(5,'Ayrıcalık','CARLA Leaderboard','https://leaderboard.carla.org/evaluation_v2_1/','Resmi sınavda ayrıcalıklı girdi yasağı','Ego ışığı, poz ve rota ayrıcalıklı. Resmi skor verilmedi.','drive.py')
    add(6,'M13/14/22/15','ROS 2 gerçek zaman','https://design.ros2.org/articles/realtime_background.html','Gecikme dağılımı ve son tarih ihlali','Sıra ve tek yazım kontrolü. Karar süresi gözlem okumasından apply_control dönüşüne kadar, simülatör adımı hariç.','bridge.py, drive.py','wall')
    add(6,'Devreye alma','ROS 2 yaşam döngüsü','https://design.ros2.org/articles/node_lifecycle.html','Çalışan süreç ile sürüş yetkisini ayırma','Yerel deney servislerinde ping ve aday kabulü ayrı. ROS kurulmadı.','fleet.py, simcheck.py')
    add(6,'Grafik','CARLA render','https://carla.readthedocs.io/en/latest/adv_rendering_options/','Low modunun çizim mesafesi 50 m','Town04 ve Town10HD Low. 65 m radar ayarı, 65 m RGB algısı kanıtı değildir.','bin/boot, bin/external')
    add(6,'Grafik','CARLA #4940',gh+'carla-simulator/carla/issues/4940','Düşük kalitede çökme bildirimi','Town05 yeniden başlatma ve Town03 Epic ile görüntülü. Başlangıç argümanı da değiştiğinden tek neden kanıtlanmadı.','bin/epic')
    table('01_decisions.csv',records)
if __name__=='__main__':citations()
