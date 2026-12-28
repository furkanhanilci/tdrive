# İlk uygulama • Aynı sahnede üç karar

Bu çalışmada altı yapay yolu ortak zamanlarda karşılaştıracak, eksik yol ile geç yanıtı birbirinden ayıracaksınız. Girdilerin tamamı betikte üretilir. Araç kontrolü ve model eğitimi yapılmaz.

## 1. Çalışma dizinini doğrulayın

ZIP’i çıkarın. Terminali `TAUDRIVE_Entegrasyon` klasöründe açın. `README.md` ve `05_Sablonlar` aynı düzeyde görünmeli. Windows’ta ilk komutlarda `python3` yerine `py -3` kullanabilirsiniz. Testler ve CSV üretimi için yalnız Python 3.9+ yeterli.

```bash
python3 --version
python3 05_Sablonlar/contract_tests.py
python3 07_Uygulama/ilk_deney.py cikti/temel
python3 07_Uygulama/ilk_deney.py cikti/kisa --kisa
python3 07_Uygulama/ilk_deney.py cikti/gec --gec
```

Önce tahmininizi yazın. Bir yolun son yarım saniyesi eksikse diğer beş yol ne olur? Çözücü dört milisaniye gecikirse en iyi aday değişir mi? Her çalıştırma yeni bir klasör ister. Tekrar deniyorsanız `cikti/tekrar01` gibi yeni bir ad kullanın.

| Koşul | Geçerli örnek | Tam yol | Seçim | Yanıt | Yetki alanı |
|---|---:|---:|---|---:|---|
| temel | 240 | 6 | B3 | 42 ms | B3 |
| kisa | 235 | 5 | A3 | 42 ms | A3 |
| gec | 240 | 6 | B3 | 54 ms | YETKI_YOK |

## 2. Sonucu dosyalardan kanıtlayın

1. `ham.csv` dosyasında A1 ve B1 zamanlarını filtreleyin. A1 için 0 dahil 51, B1 için 0 dahil 9 kayıt görmelisiniz. Gözlem anı yöntemlerin ortak başlangıç noktasıdır.
2. `poz.csv` içinde A1 ve B1 için 100 ms satırlarını bulun. x her ikisinde 0,4 m olmalı. B1 için ilk iki x değerini kullanın. 0 + (2 − 0) × 100/500 = 0,4. A1 ile B1’in y koordinatlarının aynı olması gerekmez.
3. `kisa/poz.csv` içinde B3’ün 3500 ms değerini bulun. Sonraki beş satırın geçerliliği 0 ve koordinat alanları boş olmalıdır. 240 satırın korunması, 240 geçerli ölçü anlamına gelmez.
4. `aday.csv` içindeki her değer, örneklenmiş noktaların (12,0) noktasına Öklid uzaklıklarının en küçüğüdür. Bu örnekte yalnız tam destekli yollar arasından en yüksek minimum uzaklığı seçiyoruz. A2 bu noktadan geçer. B3 temel koşulda 2,9187 m, A3 ise 2,2358 m değerini alır. Bu basit ölçü taşıt boyutunu, yol sınırını, hareketli nesneleri veya dinamikleri kapsamaz.
5. `karar.csv` dosyalarını karşılaştırın. `UNKNOWN` bu alıştırmada kanıt sağlanmadığı için sabit tutulur. Gecikme testi 50 ms bütçenin dışındaki sonucu reddeder. Bu betikte alternatif komut yazılmaz. Tam sistemde alternatifin de ayrıca yetkilendirilmesi gerekir.

## 3. G16 için ilk grafiği üretin

Aşağıdaki komutlar Linux ve macOS içindir. Sanal ortam yalnız bu çizim için yeterlidir. Paket kurulumu ağ erişimi gerektirebilir.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r 07_Uygulama/requirements.txt
.venv/bin/python 06_Deney_Tasarimi/plot.py cikti/temel/G16.csv
.venv/bin/python 06_Deney_Tasarimi/plot.py cikti/kisa/G16.csv
```

Windows PowerShell’de ilk komutu `py -3 -m venv .venv` ile çalıştırın. Diğer üçünde `.venv/bin/python` yerine `.venv\Scripts\python.exe` yazın. Kurulum yapamıyorsanız [örnek grafiği](ornek/temel/G16.pdf) açıp [CSV](ornek/temel/G16.csv) ile karşılaştırın.

Grafik her CSV ile aynı dizine PDF, SVG ve PNG olarak yazılır. İki eksen metre cinsindendir. Kısa koşuda B3 çizgisi x=14 m’de biter. Eksik bölümün üstüne çizgi çekmeyin. Tam G16’da seçimi vurgulayın ve sahnenin doğrulanmış yol sınırlarını ayrıca ekleyin. Gerçekleşen gelecek izini yalnız değerlendirmede kullanın.

## 4. İki bozulmayı birleştirin

```bash
python3 07_Uygulama/ilk_deney.py cikti/birlikte --kisa --gec
```

Beklenen sonuç 5 tam yol, A3 seçimi ve YETKI_YOK. Hangi satırların M09 kararını, hangilerinin M22 kararını değiştirdiğini belirtin. Örnek çıktılar [temel](ornek/temel/karar.csv), [kısa](ornek/kisa/karar.csv) ve [geç](ornek/gec/karar.csv) klasörlerindedir.

## 5. Çalışmanızı paylaşın

Kendi komutlarınızı, Python sürümünü, dört karar CSV’sini, temel ve kısa grafikleri, B1 ara hesabını ve bir hata açıklamasını saklayın. Bağımsız bir uygulayıcı yalnız komutlarınızla aynı seçimleri elde edebilmeli. Ardından [M09](../04_Moduller/M09.md) içinde üç bileşenli yörüngeye geçin. Alıştırma x ve y ile sınırlıdır. Yön açısı, dönüşüm, fiziksel denetim ve öğrenilmiş seçici ana geliştirme işleridir.

