# 04 · 31 Aralık 2026 yerleşim değişikliği

Eski depo merkezi başka bir çalışma ağacının Git dizini içindeydi. O dizini doğrudan silmek bütün bağlı kopyaların Git bağlantısını keserdi. Önce kaynaklar ve commit edilmemiş dosyalar paketlendi. Git nesneleri bağımsız depoya aktarıldı. Yeni main, eski geliştirme ucunun `346bfd339f5035d7603868df03017cf509235ec6` geçmişini izler. Eski varsayılan `dab36a5` ana geçmişin atasıdır.

| Önceki konum | Güncel karşılık |
|---|---|
| thesis_v3 içindeki Git merkezi, ayrı sürüm ve deney ağaçları | `Astra-Runner/.git` ve tek main |
| urban_v2, V1.1 ve ilk geliştirme kopyaları | [Kronoloji](01_KRONOLOJI.md), [sonuçlar](02_KARARLAR_VE_SONUCLAR.md) ve önceki Git kesitleri |
| Önceki profilin M11 ve M12 kaynakları | `src/policy_core/` |
| Önceki profilin sınama kaynağı | `validation/regression/` ve çalışma verisi `.local/regression/` |
| Kardeş tdrive | `.local/runtime/` |
| V4-Astra içindeki beş bağlantı hedefi ve kuyruk girdisi | `.local/` altında kendi dosyaları |
| Astra-Results | `.local/results/` |
| 18 adet CM çalışma kopyası | `reports/comparisons/` özetleri, `.local/results/cm-4857ebc/` kayıtları |
| Tez çalışma ağacı | `sync_pack/README.md` ve tek izlenebilirlik tablosu |
| Tez ortamının önceki kısayolu | `.local/tez` |
| Tarihsel denetim, test ve geliştirme kopyaları | Git kesiti `346bfd3` ve özel yedek |

## Geri dönüş ve yerel saklama

`.local/recovery/` yalnız makine sahibinin erişimine açıktır. `branches.bundle` eski Git başvurularını, `github.refs` o sıradaki uzak uçları içerir. `snapshots.tar.zst` kaldırılan 40 yolun yerel hali ve önceki Git merkezi dahil bir kopyadır. `local_changes.txt` içinde commit edilmemiş dosyaların 47 satırlık ayrıntılı listesi bulunur. `runtime.tar.zst` eski çalışma ortamını sanal ortam hariç tutar. Taşınan sanal ortamın önceki başlatıcıları ve yol dosyaları `venv-paths.tar.zst` içindedir. Çalışma soketleri yeniden kullanılmaz.

`legacy-workspace-binding.json` eski proje taslağını yeniden oluşturan eşleme kaydıdır. Yeniden oluşan taslağın arşivi `regenerated.tar.zst` içindedir. Bu bağlantıyı tekrar açmak eski dizini yeniden oluşturabilir. Dış disk ve araştırma ortamı silinmedi.

```bash
git bundle verify .local/recovery/branches.bundle
git bundle list-heads .local/recovery/branches.bundle
(cd .local/recovery && sha256sum -c SHA256SUMS)
git show 346bfd3:README.md
tar -I 'zstd --long=29' -tf .local/recovery/snapshots.tar.zst | head
```

Gerekirse yalnız gereken dosyayı boş ve ayrı bir kurtarma alanına çıkarın. Çalışan ağacın üzerine açmayın. Aynı diskteki yedek disk arızasına karşı ikinci fiziksel kopya sağlamaz. Gizli arşivi ve konuşmaları paylaşmayın.

## Kontrol kayıtları

İlk geçişte bağlantı testi kaldırılan `history/` yoluna işaret eden README'yi yakaladı. Bağlantılar düzeltildi. İlk eski test koşusunda ortam yerel sokete izin vermedi. 350 geçti, 1 hata, 59 alt test geçti. Yerel TCP erişimiyle tam sıralı tekrar 351 geçiş, 59 alt test, 189 uyarı verdi. Test ölçütleri değiştirilmedi. Hata ve tekrar kayıtları `.local/migration/` içindedir. Denetim paketindeki orijinal özet tablosunun yanına yalnız dizinleri uyarlanmış `KANIT_yeni.sha256` eklendi.
