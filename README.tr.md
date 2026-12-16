# subnet-calc

[English](README.md) | **Türkçe**

**CCNA 200-301**'e çalışırken yazdığım küçük bir IPv4 alt ağ (subnet) hesaplayıcısı.
Sadece Python'un standart kütüphanesini kullanıyor, kurulacak bir şey yok.

## Özellikler

- Ağ (network) adresi, yayın (broadcast) adresi, ilk/son host ve kullanılabilir host sayısı
- Alt ağ maskesi ve wildcard maskesi (ACL ve OSPF yazarken işe yarar)
- Adresin ve maskenin binary (ikili) gösterimi
- Sınıf (A/B/C/D/E) ve özel (private) / genel (public) adres kontrolü
- **VLSM**: bir ağı, verilen host sayılarına göre en büyükten başlayarak alt ağlara böler
- Uç durumları doğru hesaplar: `/30`, `/31` (noktadan noktaya, RFC 3021) ve `/32`
- **Quiz modu**: rastgele subnetting soruları sorar, yanlışta doğru cevabı ve ipucunu gösterir. Türkçe ve İngilizce.

## Kullanım

```bash
python subnet_calc.py 192.168.1.130/26
python subnet_calc.py 10.0.0.5 255.255.255.0
python subnet_calc.py --vlsm 192.168.10.0/24 60 30 12 2
python subnet_calc.py --quiz 10 --lang tr
```

Örnek çıktı:

```
Address         : 192.168.1.130
Network         : 192.168.1.128/26
Subnet mask     : 255.255.255.192
Wildcard mask   : 0.0.0.63
Broadcast       : 192.168.1.191
First host      : 192.168.1.129
Last host       : 192.168.1.190
Usable hosts    : 62
Total addresses : 64
Class           : C
Private         : yes
Binary address  : 11000000.10101000.00000001.10000010
Binary mask     : 11111111.11111111.11111111.11000000
```

### VLSM

`192.168.10.0/24` ağını 60, 30, 12 ve 2 host'luk alt ağlara bölmek:

```
 Need  Subnet             Mask             Range                             Broadcast
--------------------------------------------------------------------------------------------
   60  192.168.10.0/26    255.255.255.192  192.168.10.1 - 192.168.10.62      192.168.10.63
   30  192.168.10.64/27   255.255.255.224  192.168.10.65 - 192.168.10.94     192.168.10.95
   12  192.168.10.96/28   255.255.255.240  192.168.10.97 - 192.168.10.110    192.168.10.111
    2  192.168.10.112/30  255.255.255.252  192.168.10.113 - 192.168.10.114   192.168.10.115
```

### Quiz modu

Sınava hazırlanırken hız kazanmak için. Sorular özel (RFC 1918) adres aralıklarından
ve /16 ile /30 arasındaki prefix'lerden rastgele üretilir. Sorulan konular: ağ adresi,
broadcast, ilk/son host, host sayısı, maske, prefix ve wildcard. Çıkmak için `q` yazman yeterli.

```
Subnetting quiz'i - 10 soru. Çıkmak için 'q' yaz.

[1/10] 10.79.81.11/22 adresinin ağ (network) adresi nedir? 10.79.80.0
Doğru!

[2/10] 255.255.255.252 maskesinin prefix uzunluğu (CIDR) kaçtır? 29
Yanlış. Doğru cevap: 30.
İpucu: 30 tane 1, ardından 2 tane 0.
```

## Hızlı subnetting yöntemi

Quiz'deki "blok boyutu" ipucu şu yönteme dayanıyor:

1. Maskede 255 ya da 0 olmayan okteti bul (ilgili oktet). Örnek: `/22` = `255.255.252.0`, ilgili oktet `252`.
2. Blok boyutu = `256 - 252 = 4`. Ağlar bu oktette 4'er 4'er artar: 0, 4, 8, ..., 80, 84...
3. `10.79.81.11` için üçüncü oktet 81. 81'den küçük ya da eşit olan son 4'ün katı 80, yani ağ adresi `10.79.80.0`.
4. Broadcast, bir sonraki ağın (`10.79.84.0`) bir eksiği: `10.79.83.255`.

## Testler

```bash
python -m unittest -v
```

## Sonraki fikirler

- IPv6 desteği
- Birden fazla ağın özetlenmesi (route summarization)
