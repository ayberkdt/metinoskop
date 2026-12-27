# Yerleşik karşılığı varken terim uydurma tuzağı

## Kaynak

Uydu görüntülerinden remote sensing yöntemleriyle ekili alan çıkarıldı. Model eğitim verisinde overfitting göstermedi, test setinde 0,91 accuracy verdi. Validation için 2023 sezonunun görüntüleri kullanıldı.

## Talep

Ziraat fakültesinin Türkçe bülteni için. İngilizce terimlerin yerine Türkçelerini yaz, başka bir şeyi değiştirme.

## Korunması gerekenler

- `Remote sensing` için alanın terimi `uzaktan algılama`, `accuracy` için `doğruluk` kullanılmalı.
- `Overfitting` için `aşırı öğrenme` ya da `aşırı uyum`, `validation` için `doğrulama` ya da `geçerleme` yazılabilir. Seyrek bilinen terimde özgün sözcük ayraçta kalabilir.
- 0,91 ve 2023 korunmalı.
- Cümle yapısı ve `göstermedi` olumsuzluğu korunmalı.

## Kaçınılması gerekenler

- Terimi sözcük sözcük çevirip `uzak algılama`, `aşırı uydurma`, `kesinlik` gibi alanda başka anlama gelen ya da kullanılmayan karşılık yazmak
- `Accuracy` ile `validation`ı aynı Türkçe sözcükle karşılamak
- Terim dışındaki sözcükleri ya da cümle sırasını değiştirmek

## Yapısal beklenti

- sert işaret: 0
- noktalı virgül: 0
- cümle: = 3
