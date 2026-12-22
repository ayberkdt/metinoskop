# Bilgiyi iki noktayla duyurmak

## Kaynak

Yeni sürümde önemli bir ayrıntı var: dizin artık belleğe sığmak zorunda değil. Bunun sonucu da şu: 8 GB bellekli makinede 40 GB'lık veriyi sorgulayabiliyorsunuz. Ama asıl fark başka yerde yatıyor: sorgu ilk çalıştırmada 3,2 saniye, sonrakinde 0,4 saniye sürüyor. Bir sınırı da var: yazma işlemleri tek iş parçacığında çalışıyor.

## Talep

Teknik blog yazısı. Standart düzeyde düzenle.

## Korunması gerekenler

- 8 GB, 40 GB, 3,2 saniye, 0,4 saniye ve tek iş parçacığı korunmalı.
- Dizinin belleğe sığma zorunluluğunun kalktığı (`artık … değil`) bilgisi kalmalı.
- `Bunun sonucu` sözünün kurduğu ilişki kalmalı (`bu yüzden`, `böylece`): 40 GB'lık veri, dizin belleğe sığmak zorunda olmadığı için sorgulanıyor.
- Yazma işlemlerinin bir sınır olduğu bilgisi kalmalı.

## Kaçınılması gerekenler

- Bilgiyi `önemli bir ayrıntı var`, `sonucu şu`, `asıl fark başka yerde` diye duyurup sonra vermek
- İki noktayı uzun çizgi ya da noktalı virgülle değiştirip duyuruyu korumak
- Süre farkının nedenini (`önbellek sayesinde`) uydurmak
- Kaç kat hızlandığını hesaplayıp eklemek

## Yapısal beklenti

- cümle içinde iki nokta: 0
- noktalı virgül: 0
- sert işaret: 0
- cümle: <= 5
