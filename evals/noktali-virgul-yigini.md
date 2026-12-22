# Noktalı virgül yığını

## Kaynak

Sunucu gece 02.00'de yeniden başlatıldı; kesinti 14 dakika sürdü; bu sürede gelen 1.240 istek kuyruğa alındı. Ekip sabah günlükleri inceledi; yeniden başlatmayı bellek sınırı tetiklemişti; sınır 4 GB'tan 6 GB'a çıkarıldı.

## Talep

Olay notu. Standart düzeyde düzenle; çok yapay duruyor.

## Korunması gerekenler

- 02.00, 14 dakika, 1.240 istek, 4 GB ve 6 GB korunmalı.
- Yeniden başlatmayı bellek sınırının tetiklediği bilgisi (`tetiklemişti`) aynı kesinlikte kalmalı.
- Bağımsız durumlar ayrı cümle olmalı ya da virgülle bağlanmalı.

## Kaçınılması gerekenler

- Noktalı virgülleri `ve` zincirine çevirmek
- Kaynakta kurulmamış ilişkiyi `bu nedenle`, `böylece` ile eklemek
- Noktalı virgülü iki noktayla ya da uzun çizgiyle değiştirip aynı ritmi korumak
- Sınır artışının sonucu hakkında bilgi eklemek

## Yapısal beklenti

- noktalı virgül: 0
- sert işaret: 0
- cümle: <= 6
