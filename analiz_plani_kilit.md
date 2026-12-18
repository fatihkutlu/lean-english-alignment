# Analiz planı (kilitli)

**Çalışma:** Biçimsel ve doğal dil matematiğinde temsil hizalanması: güvenilirlik, türeme sızıntısı ve Lean ile doğrulanmış içerik ayrışımı
**Kilit tarihi:** Ana aşamanın ilk çalıştırılması (defter bu anı kaydeder). Plan, pilotun sadakat denetimi geçtikten sonra ve ana aşamanın verisi işlenmeden önce kilitlenir.
**Yürütme:** `lean_nl_proje.ipynb`, `ASAMA = "ana"`. Defterdeki kilit hücresi bu dosyanın SHA-256 özetini ana aşamanın ilk çalıştırılmasında kaydeder ve dosya sonradan değişirse çalışmayı durdurur.

Pilot verisi (500 teorem ve 300 insan metinli teorem) ana örneklemden ayrıktır. Yalnızca hattın uygulanabilirliğini ve bu plandaki ayarları belirlemek için kullanılmıştır; ana analize girmez.

## 1. Veri

- Kaynak: FrenzyMath/mathlib_informal_v4.19.0. Süzme: `kind == theorem`, Mathlib matematik modülleri, iç/yardımcı adlar ve aynı tipli kopyalar çıkarılmış; uzunluk sınırı 256 belirteç (all-MiniLM-L6-v2) ve 1.024 bayt. Havuz: 134.893 teorem.
- Ana örneklem: 4.000 teorem, alanlara orantılı tabakalı, tohum 2026.
- İnsan metinli örneklem: docstring'li (en az 5 sözcük) teoremlerden, ana ve pilotla ayrık, alanlara orantılı 4.000 teorem. Ana örneklemdeki docstring'li teorem sayısı (558) plandaki 800 eşiğinin altında kaldığı için planın yedeği olarak eklenmiştir.
- Doğal dil kaynakları ve aileleri: mathlib_informal ve Math2Vec `nl_informal` metinleri (mathlib_informal ile birebir aynı olanlar çıkarılmış) aynı ailedir (frenzy); Herald (adın son parçası ve sonuç kısmıyla eşleşen, ikincil); docstring (insan); üretim A ve B (uretim). Üretim: Anthropic API üzerinden Claude Sonnet 5.5 (`claude-sonnet-5-5`), modelin varsayılanı olan uyarlanır düşünme açık (düşünme içeriği kullanılmaz), en çok 4096 çıktı belirteci, sabit istem (Lean tip sınıfı yazımını açıklayan ve çeviride Lean/Mathlib adı kullanılmamasını, standart kavramların tanımlanıp açıklanmamasını ve ifadenin bir ders kitabındaki teorem kadar kısa, tek sürüm ve yorumsuz verilmesini isteyen kurallarla; çeviri `<statement>` etiketleri arasından alınır, etiket dışı metin atılır ve ham yanıt saklanır). Pilotta yerel modellerle sadakat %60 (Qwen2.5-7B-Instruct) ve %58 (Qwen3-8B) çıktığı için model değiştirilmiş; Sonnet'in ilk pilotunda çevirilerin %90'ı ters tırnaklı Lean adları içerdiği ve %5,4'ü 512 belirteç sınırında kesildiği için istem ve sınır yeniden düzenlenmiştir. API güncel modellerde sıcaklık gibi örnekleme ayarlarını kabul etmediğinden çağrılar varsayılan örneklemeyle yapılır; aynı istem farklı çağrılarda farklı çıktı verebileceği için her çeviri, dönen model kimliği ve belirteç sayılarıyla birlikte saklanır ve veriyle yayımlanır. Tam çalıştırma Message Batches API ile yapılır; model, istem ve ayarlar anında API ile aynıdır; A metinleri gösterimli özgün ifadeden (`lean_tam`), B metinleri adları değiştirilmiş ifadeden (`yeniden_adlandirma`); yalnızca ana örneklem için.

## 2. Biçimsel gözlemler ve müdahaleler

- Lean 4.19.0, mathlib v4.19.0. Eşdeğer biçimler: `lean_tip` ve `lean_imza` (veriden), `lean_tam` (gösterimli), `lean_gosterimsiz`, `yeniden_adlandirma` (bütün bağlayıcılar x₁, x₂, …; tanımsal eşitlikle denetlenir), `hipotez_sirasi` (iki yönlü ispat terimi tip denetiminden geçer).
- Müdahaleler (üç yazımda: gösterimsiz, gösterimli, adları değiştirilmiş): `terim_silme` (mantıksal olmayan sabitler takma adla; tanımsal eşitlikle denetlenir), `olumsuzlama`, `iliski_degisimi`, `hipotez_dusurme`, `niceleyici_degisimi`. Bozucu müdahalelerde doğrulama iyi biçimlilik denetimidir (tip denetimi, önerme olma, özgün ifadeyle indirgenebilir düzeyde eşit olmama); özgün ifadeye denk olmadıkları ayrıca kanıtlanmaz ve makalede böyle raporlanır.
- Negatif kontrol: `kontrol_hipotez_sirasi` (önermeyi koruyan yeniden yazım).

## 3. Kodlayıcılar

Dondurulmuş: ReProver erişicisi (kaiyuy/leandojo-lean4-retriever-byt5-small), all-MiniLM-L6-v2, BAAI/bge-base-en-v1.5, Qwen/Qwen3-Embedding-0.6B, jinaai/jina-code-embeddings-0.5b. Model içi analiz: Qwen/Qwen2.5-1.5B ve Qwen/Qwen2.5-Math-1.5B, gizli durumlar 0, 4, …, 28. katmanlar, maskeli ortalama havuzlama. Bir model yüklenemezse analiz kalan modellerle yürütülür ve bu raporlanır.

## 4. Kestirici ve çıkarım

- Yansız doğrusal HSIC U-istatistiği; CKA* = c / √(b_F · b_N).
- b_F yalnızca hem ad ailesi hem yazım ailesi farklı biçim çiftlerinden; aileler: lean_tip, lean_gosterimsiz (özgün ad, gösterimsiz); lean_imza (özgün ad, kaynak yazımı); lean_tam, hipotez_sirasi (özgün ad, gösterimli); yeniden_adlandirma (yeni ad, gösterimli).
- b_N yalnızca farklı kaynak ailesinden metin çiftlerinden.
- c yalnızca türememiş çiftlerden: mathlib_informal, Math2Vec ve Herald özgün adlı bütün biçimlerle; üretim A bütün biçimlerle; üretim B yeniden_adlandirma, lean_tam ve hipotez_sirasi ile eşleştirilmez. Docstring için kısıt yoktur.
- Belirsizlik: teorem düzeyinde çokluk ağırlıklı bootstrap, 1.000 çekiliş, tohum 2026, %95 yüzdelik aralık. Aynı kurulumdaki bütün kodlayıcı çiftleri aynı teoremler ve aynı çekilişlerle hesaplanır.
- Şans düzeyi: doğal dil tarafında teorem sırasının 200 permütasyonu, tek yönlü.
- Bir analiz için en az 100 teorem; bir biçim teoremlerin en az %90'ında varsa D1'e girer.

## 5. Kurulumlar

- `ana`: ana örneklem; doğal dil kaynakları mathlib_informal ve üretim B.
- `insan`: docstring'li teoremler (ana ve insan metinli örneklem); kaynaklar docstring ve mathlib_informal.
- `herald`: Herald'la eşleşen teoremler; ikincil.

## 6. Uygunluk ve karar noktaları

- Tek gözlem güvenilirliği: bir biçimsel kodlayıcının A_F(1)'i ve bir doğal dil kodlayıcısının o kurulumdaki bütün A_N(1)'leri 0,20'nin üzerinde olmalıdır. Eşiği geçmeyen kodlayıcının CKA* değeri yorumlanmaz; yalnızca ham ve ortalanmış değerler verilir. Hipotez kararları yalnızca iki kodlayıcısı da eşiği geçen çiftlerle verilir.
- Şans düzeyi: CKA* permütasyon sıfır dağılımının %95'lik eşiğinin üzerinde değilse "şans düzeyinden ayırt edilemez" diye raporlanır.
- Müdahaleler: bir müdahale türü en az 300 teoremde doğrulanmışsa H4 kararına girer; daha azında betimsel raporlanır.
- Üretim sadakati: ana aşamada rastgele 50 çevirinin elle denetiminde en az %90 sadakat. Sağlanmazsa istem düzeltilir ve Bölüm 3 analizden önce yinelenir; ikinci başarısızlıkta daha büyük bir model denenir. Değişiklik raporlanır.
- Lean ölçütleri: teoremlerin en az %90'ında en az üç doğrulanmış eşdeğer biçim; teoremlerin en az yarısında bütün sabitler takma adlı.

## 7. Deneyler

- **D1.** Her kurulum ve kodlayıcı çifti için ham CKA, ortalanmış CKA, A_F(1), A_N(1), CKA* ve permütasyon p değeri. Ortalama eğrisi sınaması (betimsel): aynı aileden iki metinle kurulan q(r) = q₀ + a/r + b/r² eğrisinin üç metinli öngörüsü, üç metnin ortalamasıyla ölçülen değerle karşılaştırılır; tolerans 0,03.
- **D2.** mathlib_informal ile Math2Vec (birincil) ve üretim A ile B (ikincil) için Ω oranı (fazlalık oranı − 1), aynı kaynak tavanı ve iki metinli ortalamada güvenilirlik kazancının aynı aile ile farklı aile arasındaki farkı.
- **D3.** Çapraz türeme sızıntısı: ½[H(lean_tam, A) + H(yeniden_adlandirma, B)] − ½[H(lean_tam, B) + H(yeniden_adlandirma, A)], düzeltilmiş ölçekte. LLM–insan farkı (insan kurulumu): özgün adlı biçimlerle mathlib_informal ile docstring hizalanmasının farkı, düzeltilmiş ölçekte (birincil); yeniden_adlandirma ile aynı fark (ikincil).
- **D4.** Her müdahale için Δ = CKA*(özgün) − CKA*(bozulmuş) ve biçim içi duyarlılık; negatif kontrol için Δ. Karşılaştırma kümesi (terim silme, niceleyici değişimi ve hipotez düşürmenin üçü de olan teoremler): terminoloji payı Δ_terim / CKA*, Δ_terim − Δ_niceleyici, Δ_terim − Δ_hipotez ve yapısal pay (Δ_niceleyici + Δ_hipotez) / CKA*.
- **D5.** Beş içerik özelliği grubu (niceleyici, hipotez, sonuç ilişkisi, bağlaçlar, nesne türleri) için artıklandırma ve Shapley paylaştırması; uygun çiftlerde; betimsel ve D4 ile karşılaştırmalı raporlanır.
- **D6.** Qwen2.5 ve Qwen2.5-Math'te katman başına CKA*; betimsel.

## 8. Hipotezler ve karar kuralları

Birincil kestirim, uygun çiftler üzerinden çekiliş çekiliş alınan ortalamadır. Bir ölçüt, %95 aralığı öngörülen yönde eşiği tümüyle aştığında sağlanmış sayılır; bir hipotez, bütün ölçütleri sağlandığında desteklenmiş, aksi hâlde desteklenmemiş sayılır. Desteklenmeyen ölçütlerde aralığın eşiği içerip içermediği ya da tümüyle öbür yanda kalıp kalmadığı ayrıca raporlanır.

| Hipotez | Ölçüt | Kurulum ve çiftler | Eşik |
|---|---|---|---|
| H1 güvenilirlik | (a) A_N(1) ortalaması − A_F(1) < 0; (b) CKA* − ham CKA > 0 | ana; (a) aynı kodlayıcılı uygun çiftler, (b) bütün uygun çiftler | (a) üst sınır < 0; (b) alt sınır > 0 |
| H2 kaynak çeşitliliği | (a) Ω oranı > 0; (b) kazanç farkı (farklı aile − aynı aile) > 0 | mathlib_informal ~ Math2Vec; uygun doğal dil kodlayıcıları | alt sınır > 0 |
| H3 türeme sızıntısı | (a) çapraz türeme sızıntısı > 0; (b) LLM − insan > 0 | (a) ana; (b) insan; uygun çiftler | alt sınır > 0 |
| H4 terminoloji baskınlığı | (a) Δ_terim / CKA* > 0,5; (b) Δ_terim − Δ_niceleyici > 0; (c) Δ_terim − Δ_hipotez > 0 | ana, karşılaştırma kümesi; uygun çiftler | (a) alt sınır > 0,5; (b), (c) alt sınır > 0 |
| H5 uzmanlaşma | yapısal pay: uzman biçimsel kodlayıcılar (ReProver, jina-code) − genel biçimsel kodlayıcılar (MiniLM, BGE, Qwen3-Embedding) > 0 | ana, karşılaştırma kümesi; doğal dil kodlayıcısı genel ve uygun | alt sınır > 0 |

Negatif kontrolde düşüşün sıfıra yakın olması beklenir; aralığı sıfırı kapsamıyorsa H4 sonuçları bu bilgiyle birlikte yorumlanır. Çift başına sonuçlar, Herald kurulumu, D5 ve D6 ikincildir ve betimsel raporlanır.

## 9. Sapmalar

Bu plandan her sapma (ör. bir modelin çalışmaması, sadakat ölçütünün ilk denemede tutmaması) gerekçesiyle birlikte raporlanır. Plan dışı her analiz keşif amaçlı diye işaretlenir.

Pilot aşamasında kilitten önce yapılan değişiklikler (pilot n = 500 teorem, 1000 çeviri; denetim her seferinde rastgele 50 çeviri): Qwen2.5-7B-Instruct ile sadakat 30/50 (%60); Qwen3-8B ve düzeltilmiş istemle 29/50 (%58); Claude Sonnet 5.5 ile ilk üretimde çevirilerin %90'ı ters tırnaklı Lean adı içerdiği ve %5,4'ü düşünme belirteçleri nedeniyle 512 sınırında kesildiği için denetim yapılmadan istem ve sınır değiştirildi; ikinci üretimde yanıtların bir kısmı yorum, başlık ya da ikinci sürüm içerdiği için `<statement>` etiketi ve tek sürüm kuralı eklendi. Son istemle üretilen rastgele 50 çeviride sadakat 49/50 (%98; uretim_A 22/22, uretim_B 27/28) bulunmuş ve eşik (%90) geçilmiştir. Pilot analizleri (Bölüm 4–5) hattın denetimi içindir ve son istemden önceki Sonnet çevirileriyle yapılmıştır.

## 10. Kod

Defterin Bölüm 2–5 kod hücrelerinin (17 hücre) kaynak metinleri sırayla, aralarına birer satır sonu konarak birleştirildiğinde UTF-8 metnin SHA-256 özeti: `2394d0512bed595b6b0433b34bdca9dd0498ef735178d0c5eb784dc267792a30`
