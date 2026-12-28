# İzole CARLA deneyi

Bu komutlar yalnız bu makinede, urban_v2 altında bulunan deney kopyalarına yöneliktir. Sürüş araştırması CARLA 0.9.15 ile sınırlıdır. Sürüm kabulü kapalıdır. Canlı bir deney sırasında ikinci bir istemciyle aynı dünyaya tick göndermeyin. Bir dünya ve bir algılayıcı soketi aynı anda yalnız bir sürüş istemcisine ayrılır.

## Servisler, testler, deneme sürüşü ve kayıt doğrulaması

Aşağıdaki blok arşive yazmaz. Önce mevcut kayıtlara bakar. Gerekirse yalnız tanımlı yerel uçları başlatır. Her yeni denemeyi farklı bir dizine kaydeder. Yeni sonuçları ana tablolara eklemez. Eski testlerin kopyası ayrıca iki dakika kadar sürebilir. GPU'lar zaten meşgulse birden fazla kampanyayı üst üste bindirmeyin.

```bash
set -euo pipefail
cd /home/otonom/Desktop/FH/Academic/Thesis/urban_v2
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
bin/check
bash bin/oldtests >"logs/archived_repeat_$(date +%s).log" 2>&1
CARLA_PORT=28740 bin/boot client repeat.py main0 --smoke
CARLA_PORT=28770 bin/boot client selected.py 0
CARLA_PORT=28760 bin/boot client selected.py 1
bin/boot python audit.py
bin/boot python evidence.py
bin/boot python decisions.py
bin/boot python authority.py
bin/boot python closing.py
python3 workbook.py
python3 viewer.py
node tests/check_viewer.cjs
bin/boot python verify.py
```

**Kontrolün geçmesi dosya bütünlüğünü gösterir.** Sürüş kabulü için records/qualification.json içindeki release alanına bakılır. Çalışan servisler bu kaydı otomatik olarak geçerli bir güvenlik onayına dönüştüremez. Bu kayıt bir kabul kararıdır. Deney portları üzerinden komut verilmesini engelleyen bir erişim denetimi sağlamaz.

- bin/env.sh konumları frozen/configs/environment.json içinden alır. Sunucu Python 3.10, CARLA istemcisi Bench2Drive ortamı. Ana ortama paket kurulmaz. XLSX dışa aktarımı önbellekteki XlsxWriter ile çalışır.
- bin/check önce arşiv ve sabitlenmiş deney dosyalarını doğrular. fleet.py up eksik uçları açar. Sonra CPU işlem kimlikleri ve ping yanıtları, dört GPU çalışanında üçer test görseliyle çıkarım, altı dünyada sürüm ve ayarlar, yeni birim testleri ve kayıt denetimi gelir. Boştaki sunucuda bağlantı testi yapın. Uzun koşularda tek bağlantılı kontrol servisi meşgul kalabilir.
- Soğuk başlangıçta harita yüklenene kadar ilk CARLA bağlantısı zaman aşımına uğrayabilir. Aynı bin/check komutu mevcut işlem kimliklerini koruyarak tekrar çalışır. Harita ve adım ayarları ilk kurulumda simcheck öncesi world_setup.prepare ile eşlenir. Önceden çalışan dünyalar için salt okuma yapılır.
- Ana kampanyanın özgün verileri records dizininde. İstemci sıralı, her koşu için 620 adım üst sınırı, 50 ms sabit adım, taşıt otomatik vites. Uygulanan komutlar cmd alanındadır. truth yalnız çevrimdışı değerlendirme içindir. Algılayıcının tüm piksel ve ham radar akışı kaydedilmez. Oturum kayıtlarından piksel düzeyinde çıkarım tekrarı yapılamaz.
- outputs/v2 altındaki derlenmiş dosyalar bu makineye aittir. Başka makineye taşınabilirlik ölçülmedi. Çalışan süreçler yerel oturum süreçleridir. Yeniden açılışta otomatik sistem hizmeti kurulmadı.

## Portlar

| İşlev | Adres |
|---|---|
| Faz 1 izole kopya | 127.0.0.1 port 19641 |
| İlk iki Town04 bölümü, tam deney | 19644, 19645 |
| Uyarlanmış V1.1 kopyaları | 19647, 19648 |
| Harita ve ek deneylerde tam sürüm | 19649, 19650 |
| Öğrenilmiş grubu yüklemeyen araştırma profili | 19651, 19652 |
| GPU 0 algılayıcıları | data/urban.sock, urban2.sock, urban3.sock |
| GPU 1 algılayıcısı | data/p1ssd.sock |
| Ana Town04 simülatörleri | 28740, 28750 |
| Ek Town04 simülatörleri | 28760, 28770 |
| Town05 ve Town03, Epic | 28780, 28790 |

Town10HD_Opt için 28770 üzerinde önce Town10HD_Opt kullanıldı. Ek sınavlar sırasında bu port Town04'e geçti. Tekrar komutu ilgili haritayı yükler. Town05 ilk Low denemesinin kullandığı 28760 çökmeden ve istemci çıkışından sonra Town04 için yeniden açıldı. İlk iki kontrol pilotu ve yorumlayıcılı V1 kopyası kapatıldı. Eski sistemin servisleri bu listede bulunmuyor.

## Tüm eşleşmeleri yeni dosyalara yeniden çalıştırma

```bash
set -euo pipefail
cd /home/otonom/Desktop/FH/Academic/Thesis/urban_v2
python3 fleet.py up
for item in 28740/main0 28750/main1 28740/loo0 28750/loo1 28780/Town05 28790/Town03 28770/restart 28760/contact 28770/factors 28770/holdout0 28760/holdout1 28770/fix0 28760/fix1 28770/Town10HD_Opt
do
  CARLA_PORT="${item%/*}" bin/boot client repeat.py "${item#*/}"
done
```

Bu seri tekrar aynı planı kullanır. Eşzamanlı bilgisayar yükü ve simülatör başlangıç anı değişeceğinden eşit duvar zamanı beklenmez. Tekil yeni grubun özetini bin/boot python metrics.py ile grup dizini adını vererek üretin. Mevcut kanıtın sayısal özeti ana dizinlerdeki dosyalardan oluşturulur. Faz 1 ve kalibrasyon sabittir. Kalibrasyon deneyini yeniden ölçmek için kayıtları silmeyin. bench.py ve phase1.py özgün dizinde tamamlanan işleri atlar.

## Kanıtı yeniden hesaplama

Aynı girdi karşılaştırmaları için her i değeri 0 ve 1 olmak üzere bin/boot python replay.py i ve bin/boot python perception_replay.py i komutları kullanılır. Yeniden oynatma kendi teslim süresi hatalarını ayrıca sayar. Bunlar yeni çevrimiçi sürüş değildir. Özgün sonuçlara dönmek için paketlenmiş kanıtın salt okunur kopyasını kullanın. records/phase1.sha256 dosyasını yeniden üretmeyin.
