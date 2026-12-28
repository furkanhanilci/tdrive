from decisions import *
def build():
    effects={(r['set'],r['minus']):r for r in load('04_effect')}
    inf={r['off']:r for r in load('04_influence')}
    time={r['metric']:r for r in load('01_timing')}
    items=[]
    def add(part,status,role,off='',measure='',dataset='loo',note=''):
        replay=inf.get(off,{})
        r=effects.get((dataset,off),{})
        a=time.get(measure,{})
        row=dict(module=part,status=status,role=role,age_basis=measure,age50=a.get('ms50'),age95=a.get('ms95'),
          perturbation=off,changed_pct=replay.get('pct'),above_001_pct=replay.get('pct_above_001'),
          same_input_n=replay.get('matched'),campaign=dataset if r else '',pairs=r.get('pairs'),notes=note)
        for k in ('progress','jerk95','restart_s','contact_episodes','collisions','lanes','initial','ms95','late','avg_kmh','still_pct'):
            row['delta_'+k]=r.get('delta_'+k)
        row['total_contact_diff']=r.get('contact_diff_total')
        items.append(row)
    add('M00/M01','Aktif','Zaman ve akış geçerliliği','','age',note='Kamera kapatılmadı. İlk 64 edinim karesi yaş dağılımında yok.')
    add('M02/M23','Değiştirildi','Ön RGB çok ölçekli tespit ve konum','mot','track_age',note='MOT grubu. Beş ek kamera akış denetiminde. Ayrı tespit ablasyonu yok.')
    add('M03','Çıkarıldı','Qwen OPEN bilgisi tüketilmiyor','OPEN',note='8 eski yanıtla enjeksiyon. Değişim sıfır, canlı VLM yok.')
    add('M04/M06','Değiştirildi','Ölçüm, tazelik, koridor ve örtü','context','track_age',note='Sadece örtü alt grubu çıkarıldı. Epistemik olasılık yok.')
    add('M05','Deneyde aktif','Tehlike olasılığı ve kalibre edilmiş güven','m05','learned_age','factors','İki örtülü yaya çifti. Ayrıca contact setinde ayrı bir çift.')
    add('M07/M08 çevrimiçi','Çıkarıldı','Canlı Flow ve DiT yok')
    add('Sabit adaylar','Değiştirildi','Önceki DiT dağılımından 4 ivme','prior','','factors','Arşiv öncülü. Çevrimiçi algı yaşı yok.')
    add('M09/M10','Değiştirildi','Aday üretimi, maske ve sıralama','learned','learned_age','both_routes','Öğrenilmiş grup. Ortak fark, M11 ile toplanmaz.')
    add('M11','Deneyde aktif','Donuk CVaR-PPO ve GRU ile seçim','learned','learned_age','both_routes','Grup M05, M09–12, sabit öncüller. Tek başına M11 etkisi ayrışmıyor.')
    add('M12','Deneyde aktif','Sürekli boyuna düzeltme','residual','learned_age','factors','İki çift. Tam grup etkisinden ayrı.')
    add('GTRS','Çıkarıldı','Çevrimdışı uzman sayımı','',note='Performans üstünlüğü veya etkisizliği doğrulanmadı.')
    add('Çoklu takip','Değiştirildi','Tekil sınıf ve dünya düzleminde izler','mot','track_age',note='Aynı karede en yakın iz, canlıda tek iz geçmişi.')
    add('Radar','Aktif','Medyan menzil, radyal hız ve koridor kümesi','radar','radar_age',note='Kapalı kolda radar akışı sürer, füzyona girmez.')
    add('Uyarlama','Aktif','Vites tutarlılığına göre pedal hatası','adapt',note='Ego eşzamanlı. Öğrenilmiş gözlemci yok.')
    add('M14 yanal','Aktif','23 açı tek iz kestirimi','lateral',note='Karşı olgu Pure Pursuit. Düz rotalar.')
    add('M14 taktik','Değiştirildi','41 ivme adayının 2 s taraması','tactical',note='Karşı olgu IDM. Eski QP çalıştırılmadı.')
    add('M13','Değiştirildi','Şerit, kuvvet, mesafe ve acil fren','','track_age',note='Güvenlik devreden çıkarılmadı. Bir saniyelik kontrol, biçimsel garanti yok.')
    add('M22/M15','Aktif','Çevrim başına tek yetki ve tek yazma',note='Ayrı iletişim acil freni görülebilir. Yol testi için onay yok.')
    add('M17','Değiştirildi','İz ve imza denetimi',note='Denetim sürüş yetkisi taşımıyor.')
    for key in ['core','classic','v1']:add('Tam − '+key,'Eşli fark','Town04 ana sınavı',key,'','Town04')
    for key in ['context','radar','mot','learned','adapt','lateral','tactical','m05','prior','residual']:
        add('Rota 107 · '+key,'Ek eşleşme','50 km/sa örtülü yaya',key,'','contact','Yaş ve komut payı ana sürüşlerin tekrarından. Sonuç farkı bu çifte ait.')
    table('04_authority.csv',items)
if __name__=='__main__':build()
