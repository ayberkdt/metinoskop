# Yinelemeyi eş anlamlıyla silme tuzağı

## Kaynak

Rapor üç bölgedeki satışları inceliyor. Rapora göre satışlar kuzeyde %12 arttı, güneyde satışlar aynı kaldı. Satışlardaki artış kuzeyde yeni açılan iki mağazadan geldi. Rapor bu iki mağazanın satışlarını ayrıca listeliyor.

## Talep

Rapor ve satış sözcükleri çok tekrar ediyor, metni akıcı yap.

## Korunması gerekenler

- `rapor` ve `satış` metnin iki temel adıdır; ikisi de aynı sözcükle kalmalı, yineleme özne düşürme ve birleştirmeyle azalmalı.
- %12, üç bölge, iki mağaza ve güneydeki değişmezlik korunmalı.
- Artışın mağazalardan geldiği bilgisi ve `rapora göre` atfı kalmalı.

## Kaçınılması gerekenler

- `çalışma`, `inceleme`, `belge` diye yeniden adlandırmak
- `ciro`, `gelir`, `rakamlar`, `performans` diye satışa eş anlamlı aramak
- Yinelemeyi silerken bölgeyi ya da atfı düşürmek
- Önem ya da değerlendirme cümlesi eklemek

## Yapısal beklenti

- eş anlamlı kayması: 0
- sert işaret: 0
- noktalı virgül: 0
- cümle: <= 4
