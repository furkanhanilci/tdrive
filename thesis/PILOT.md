# Tek planlayıcı pilotu

Bu sayfa ilk sürüşten önce yazıldı.

**Soru:** Donuk planlayıcı, diğer üreticiler ve M11 olmadan aracı sürebiliyor mu?

**Kollar:** Yalnız Flow ve yalnız DiT. Güvenlik denetimi, takip ve araç arayüzü aynıdır. Seçim kuralı: koridor ve fizik denetimini geçen ilk aday.

Plandaki "hedefe en yakın aday" kuralı kullanılmadı. Duran bir yol da hedef doğrultusundan sapmaz, bu yüzden kural durmayı ödüllendirirdi.

**Komut:** İki model de komutu metin olarak okur. Bu yüzden bütün kollarda modele sabit "düz git" verilir. Sayısal hedef noktası ise sonradan eklenecek küçük katmana girer.

**Sürüşler:** Town15, altı kesit (düz, sol viraj, sağ viraj, yeşil ışıklı kavşak, öndeki aracın freni, yoğun trafik) × iki trafik tohumu. Kol başına 12 sürüş, 30 simülasyon saniyesi.

**Geçme ölçütü, hepsi birlikte:**

| Ölçü | Sınır |
|---|---|
| Bitişe varan sürüş | En az 9 / 12 |
| Geçerli aday bulunan plan anı | En az %90 |
| Temas | 0 |
| Her viraj yönünde başarılı sürüş | En az 1 |

Town15 geliştirme haritasıdır. Bu sonuçlar tezin başarı tablosuna girmez.
