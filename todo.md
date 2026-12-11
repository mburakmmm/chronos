# Chronos geliştirme ve sürüm takip planı

Bu dosya, `AGENTS.md` içindeki bağlayıcı kuralları uygulanabilir sürümlere ve doğrulanabilir iş kalemlerine dönüştüren canlı takip belgesidir. Chronos geliştirilirken ana iş sırası ve sürüm kapıları burada izlenir.

## Takip kuralları

- `[x]` yalnızca iş tamamlandıktan ve kanıtı kaydedildikten sonra kullanılır.
- `[ ]` henüz tamamlanmamış işi gösterir.
- Her sürüm, kendinden önceki sürümün çıkış kapısı geçilmeden başlayamaz.
- Her özellik için geçerli Nox sözdizimi, deterministik test ve derlenen örnek gerekir.
- Bir komut gerçekten çalıştırılmadıysa başarılı kabul edilmez.
- Nox API'si belirsizse önce küçük bir derleme POC'si hazırlanır; API tahmin edilmez.
- `noxc fmt`, `noxc check`, `noxc test`, örnek derlemeleri ve ilgili backend kontrolleri sürüm kanıtına yazılır.
- Ürün kodu ve test aynı sürüm diliminde tamamlanır; belgesiz veya testsiz genel API tamamlanmış sayılmaz.
- Kapsam dışı özellikler, ilgili onay ve doğrulama kapısı açılmadan MVP'ye alınmaz.
- Nox compiler/runtime/stdlib değişikliği ve herhangi bir yayın işlemi açık kullanıcı onayı gerektirir.
- Sürüm numaraları SemVer ile takip edilir. `0.x` içindeki kırıcı değişiklikler de `CHANGELOG.md` ve geçiş notlarında açıkça belirtilir.

## Güncel durum — 2026-11-26

- [x] Faz 5, `v0.5.0` kaynak sürümüyle kapandı.
- [x] Faz 6 geliştirme manifestini `0.6.0-dev` sürümüne ve CI araç zincirini Nox 2.2.70’e taşı.
- [x] Chronos’un gerçek Git paketini ve sabitlenmiş Nyx/Aether örneklerini LLVM/QBE üzerinde doğrula.
- [x] RTK kurallarını Chronos Codex ana oturumlarına ve alt ajanlarına ekle. Etkinleştirme, Codex’in proje hook incelemesine bağlıdır.

## İlk envanter — 2026-11-09

- [x] Depodaki 976 satırlık `AGENTS.md` baştan sona incelendi.
- [x] Çalışma dizini envanteri çıkarıldı: şu anda yalnızca `AGENTS.md` bulunuyor.
- [x] Dizinin henüz bir Git çalışma ağacı olmadığı doğrulandı.
- [x] Kurulu compiler doğrulandı: `noxc 2.1.0`.
- [x] Kurulu `noxc` komutları ve LLVM/QBE backend seçenekleri incelendi.
- [x] Resmi Nox `time`, `concurrency`, `os`, `fs`, `json`, `test`, paket, modül ve backend belgeleri incelendi.
- [x] Dokümantasyondaki önemli yeni gerçek kaydedildi: `nox.time.boot_ms()` cihaz askıda kaldığında geçen süreyi de kapsayan monoton sayaçtır.
- [x] Dokümantasyondaki önemli yeni gerçek kaydedildi: task cancellation kooperatiftir ve görev bir `await` noktasına ulaşmadıkça çalışmayı kesmez.
- [x] Dokümantasyondaki önemli yeni gerçek kaydedildi: LLVM scheduler çok iş parçacıklı M:N, QBE scheduler tek iş parçacıklı ve kooperatiftir.
- [x] Desteklenen çekirdek API’leri derlenip çalıştırılan Nox POC’leriyle doğrula. [Phase 0 çıkış kapısı](#phase-0-çıkış-kapısı)
- [x] Kaynak dizin düzenini ve paket alias/import davranışını derlenen POC ve 1.0 Git tüketicileriyle doğrula. [Yayın doğrulaması](docs/release-1.0.0.md#verification)

## Değişmez ürün sınırları

- Chronos küçük/orta ölçekli, Nox-native, uygulama içi bir zamanlama kütüphanesidir.
- MVP; UTC one-shot, elapsed delay, fixed-rate, fixed-delay, beş alanlı UTC cron, in-memory scheduler, manual tick, senkron executor ve sınırlı execution policy desteğidir.
- Takvim zamanı UTC epoch ile, geçen süre ve beklemeler uygun monoton saatle temsil edilir; bu iki alan birbirine dönüştürülmez.
- Cron MVP'si yalnızca UTC'dir. IANA timezone/DST desteği varmış gibi davranılmaz.
- Trigger hesabı execution'dan ayrıdır; saf trigger kodu uyumaz, task başlatmaz, I/O veya callback çalıştırmaz.
- Varsayılan executor inline/senkron ve varsayılan overlap davranışı `forbid` olur; daha geniş concurrency ancak iki backend'de doğrulanırsa eklenir.
- Gizli global scheduler, import sırasında iş çalıştırma ve kontrolsüz module-level mutable registry kullanılmaz.
- In-memory işlerin process kapanınca kaybolduğu açıkça belgelenir.
- Exactly-once, otomatik timeout enforcement, local-time cron, güvenli task cancellation veya dağıtık koordinasyon doğrulanmadan vaat edilmez.
- Core; Nyx, Aether, Aura, Feather, Nova, Rune veya Noxen'e bağımlı olmaz.
- Shell string, kullanıcı kodu veya cron ifadesi çalıştırılmaz.
- Retry, catch-up, history, event buffer, job sayısı ve concurrency sınırları açık ve sonlu olur.

---

# Phase 0 — `0.0.x` platform doğrulama ve mimari temel

Amaç: Ürün koduna başlamadan önce Nox 2.1.0 gerçeklerini derlenebilir kanıtlarla sabitlemek ve yanlış dizin/API seçimini önlemek.

## 0.0.1 — Depo ve paket iskeleti

- [x] Git kullanım biçimini netleştir ve `main` branch ile yerel depoyu başlat.
- [x] Phase 0 dosyaları gözden geçirildikten sonra başlangıç commit'ini oluştur (`1870ec1`).
- [x] Gerçek Nox paket formatına uygun en küçük `nox.json` dosyasını oluştur.
- [x] Harici bağımlılık yoksa `requires` alanını boş tut; gereksiz `nox.lock` üretme.
- [x] Library package için `entry` gereksinimini ve doğru entry dosyasını derleme POC'siyle belirle.
- [x] Tüketici proje POC'si ile dependency alias çözümlemesini doğrula.
- [x] Şu iki yerleşimi deneyip gerçek import yolunu kanıtla:
  - depo kökünde `cron.nox` gibi modüller;
  - `chronos/cron.nox` gibi namespace klasörü.
- [x] Sonuçtan sonra kaynak, test ve örnek dizin düzenini `docs/architecture.md` içine kaydet.
- [x] Yalnızca gerçekten kullanılacak dosya ve dizinleri oluştur; boş placeholder modüller oluşturma.
- [x] Derleme çıktıları, LLVM IR, QBE IL/assembly, test çıktıları ve geçici POC dosyaları için `.gitignore` ekle.
- [x] `README.md`, `CHANGELOG.md` ve `CONTRIBUTING.md` başlangıç içeriklerini oluştur; doğrulanmamış özellik vaat etme.
- [x] Proje lisansını kullanıcı kararıyla MIT olarak seç ve gerçek `LICENSE` dosyasını ekle.

## 0.0.2 — Toolchain ve capability matrisi

- [x] `noxc version` sonucunu, compiler yolunu, host OS/architecture bilgisini ve test tarihini `docs/capabilities.md` içine yaz.
- [x] Kurulu LLVM ve QBE toolchain bileşenlerini doğrula.
- [x] Aynı minimal programı `--backend llvm` ve `--backend qbe` ile derle ve çalıştır.
- [x] `--profile hosted` ve uygun saf modüller için `--profile freestanding` davranışını doğrula.
- [x] `noxc fmt`, `noxc check`, `noxc test`, `noxc build` ve `noxc run` akışlarını küçük proje üzerinde doğrula.
- [x] Her capability için durum, kaynak, compiler sürümü, backend ve `verified / limited / missing` sonucu kaydet.
- [x] Minimum desteklenen Nox sürümünü kanıt olmadan sabitleme; ilk uyumluluk kararını test sonuçlarından sonra ver.

## 0.0.3 — Zaman API'si POC'leri

- [x] `nox.time.now_ms()` duvar saati/UTC epoch davranışını derle ve çalıştır.
- [x] `nox.time.now()` ve `from_epoch_ms()` dönüşümünü doğrula.
- [x] `DateTime` alanlarını ve `to_epoch_ms()` round-trip davranışını sınır örnekleriyle doğrula.
- [x] `DateTime` constructor'ın geçersiz tarihleri kabul edip etmediğini POC ile belirle; Chronos doğrulamasını buna göre tasarla.
- [x] `instant_now()`, `Instant.elapsed_ms()` ve `Duration.as_ms()` kullanımını doğrula.
- [x] `boot_ms()` fark ölçümünü doğrula ve delay semantiğinde suspend süresinin sayılıp sayılmayacağına karar ver.
- [x] `sleep_ms()` çağrısını LLVM ve QBE altında çalıştır; core unit testlerinde gerçek sleep kullanma.
- [x] `sleep_ms()` çağrısının eşzamanlı task'lara etkisini LLVM ve QBE scheduler POC'siyle ölç.
- [x] UTC-only ve timezone API eksikliği bulgusunu `docs/time-semantics.md` ile `docs/timezones.md` içine yaz.
- [x] Epoch, duration ve toplama işlemleri için kullanılacak kesin Nox integer tipini ve overflow davranışını doğrula.

## 0.0.4 — Dil, callback ve hata modeli POC'leri

- [x] Typed function value ile handler geçirme ve çağırmayı doğrula.
- [x] Closure capture ve handler collection içinde saklama davranışını iki backend'de doğrula.
- [x] Class, generic, protocol/arayüz veya seçilecek alternatif dispatch modelini derleyen küçük örneklerle doğrula.
- [x] `T | None`, result alternatifi ve custom exception kullanımını doğrula.
- [x] Handler exception yakalama ve scheduler state'ini koruma için minimal örnek derle.
- [x] Dictionary/list içinde job ve callback saklama sınırlarını doğrula.
- [x] Module-level state'in LLVM worker başına kopyalanması riskini mimari karara dönüştür; core registry'yi module global yapma.
- [x] Reentrant callback'in scheduler'a add/remove çağrısı yapabilmesi için uygun mutation modelini POC ile doğrula.

## 0.0.5 — Concurrency POC'leri ve sınır kararı

- [x] `async def`, `spawn`, `Task[T]`, `await` ve exception propagation örneklerini iki backend'de derle.
- [x] `Task.cancel()` kooperatif cancellation davranışını doğrula; await etmeyen işin kesilemediğini kaydet.
- [x] `Channel[T]` ve kapasite/backpressure davranışını doğrula.
- [x] QBE spawn argüman/sonuç tip kısıtlarını Chronos tasarımı açısından test et.
- [x] `nox.thread`, `ThreadHandle` ve `ThreadChannel` yalnızca background executor için gerçekten gerekliyse incele. MVP manual-tick/inline baseline için gerekli olmadığına karar verildi.
- [x] Güvenli wake-up mekanizması kanıtlanamazsa background scheduler'ı ertele ve manual tick'i resmi portable mod yap.
- [x] Gerçek cancellation/isolation yoksa execution timeout özelliğini desteklenmiyor olarak işaretle.

## 0.0.6 — Mimari karar kayıtları

- [x] Public trigger contract'ını kesinleştir: varsayılan `next_fire_after` strict/exclusive olur.
- [x] Cron grammar kararını kesinleştir: beş alan, UTC, minute resolution, desteklenen wildcard/list/range/step biçimleri.
- [x] DOW numaralandırmasını kesinleştir; Sunday=`0`, MVP'de `7` değerini reddet.
- [x] DOM/DOW kuralını kesinleştir; iki alan restricted ise OR kullan.
- [x] Cron expression uzunluğu, expanded value sayısı, arama yılı ve iteration sınırlarını belirle.
- [x] One-shot geçmiş zaman varsayılanını ve misfire policy ile ilişkisini belirle.
- [x] Fixed-rate anchor ve missed occurrence hesabını belirle.
- [x] Fixed-delay'in completion state'e bağlı olduğunu kaydet; onu saf fixed-rate trigger gibi modelleme.
- [x] Aynı anda due olan işler için deterministik sıralama anahtarını belirle.
- [x] Error taxonomy, timestamp sınırı, duration `0`/negatif/overflow davranışını belirle.
- [x] Temel güvenlik threat modelini `docs/security.md` içine yaz.
- [x] Kararları `docs/architecture.md`, `docs/time-semantics.md`, `docs/cron.md` ve `docs/concurrency.md` içinde kaydet.

### Phase 0 çıkış kapısı

- [x] Kritik hiçbir public API, callback, import, time veya concurrency varsayımı yalnızca dokümana dayanıyor olmasın; gerekli olanlar derlenmiş POC ile kanıtlansın.
- [x] LLVM ve QBE temel POC sonuçları kaydedilmiş olsun.
- [x] `docs/capabilities.md` gerçek komut ve sonuçlarla tamamlanmış olsun.
- [x] Kaynak yerleşimi ve paket import yolu kesinleşmiş olsun.
- [x] MVP destek matrisi ve ertelenen yetenekler açıkça listelenmiş olsun.

---

# Phase 1 — Chronos `0.1.0`: saf zaman, trigger ve UTC cron

Amaç: Scheduler veya gerçek sleep olmadan çalışan deterministik scheduling çekirdeği.

## 0.1.0 — Zaman modeli ve fake clock

- [x] Doğrulanan Nox tipleriyle UTC epoch timestamp ve nonnegative duration temsilini uygula.
- [x] Duvar saati ile monoton elapsed time değerlerinin isim ve tür düzeyinde karışmasını engelle.
- [x] Overflow/underflow kontrollü millisecond arithmetic yardımcılarını uygula.
- [x] Timestamp destek aralığını ve hata davranışını tanımla.
- [x] Production clock adapter'ını uygula.
- [x] Kontrollü advance edilebilen `FakeClock` uygula.
- [x] Wall-clock forward/backward jump senaryoları için deterministik test ekle.
- [x] Monotonic delay ve calendar deadline farkını test et.

## 0.1.0 — One-shot ve interval trigger'ları

- [x] Tek UTC timestamp için one-shot trigger uygula.
- [x] Exact boundary, past, future ve completed/no-next durumlarını test et.
- [x] Elapsed delay başlangıç/registration semantiğini uygula ve test et.
- [x] Fixed-rate trigger'ı initial anchor üzerinden matematiksel hesapla; uzun tekrar döngüsü kullanma.
- [x] Interval `<= 0`, çok büyük interval ve overflow durumlarını reddet.
- [x] Missed fixed-rate occurrence hesabının schedule anchor'ı kaydırmadığını test et.
- [x] Tüm recurring sonuçların strictly increasing olduğunu property benzeri geniş veri setiyle test et.
- [x] Fixed-delay için yalnızca saf tanım/configuration oluştur; completion tabanlı state transition Phase 2'de scheduler ile tamamlanır.

## 0.1.0 — Beş alanlı UTC cron parser

- [x] `minute hour day-of-month month day-of-week` alanlarını uygula.
- [x] `*`, literal, comma list, inclusive range, `*/step` ve `range/step` desteğini uygula.
- [x] Allowed values koleksiyonlarını sorted/unique hale getir.
- [x] Yanlış alan sayısı, boş alan, trailing comma, duplicate separator ve invalid token'ları reddet.
- [x] Step `0`/negatif, reversed range ve out-of-range değerleri reddet.
- [x] Her parser hatasında alan ve problemli token bilgisini güvenli biçimde döndür.
- [x] Expression uzunluğu ve expansion sınırlarını uygula.
- [x] Altı/yedi alanlı ve Quartz `? L W #` ifadelerini açıkça reddet.
- [x] Parser'ın shell, OS cron, eval veya user code çalıştırmadığını test/inceleme ile doğrula.

## 0.1.0 — Bounded cron next-fire hesabı

- [x] Strictly-after referanstan bir sonraki minute boundary hesabını uygula.
- [x] Month/day/hour/minute alanlarında bounded calendar jump yaklaşımı kullan; sınırsız minute scan yapma.
- [x] Leap year, February 29, month length ve year rollover hesaplarını test et.
- [x] DOM/DOW OR semantiğinin wildcard/restricted kombinasyonlarını test et.
- [x] Seconds/milliseconds içeren reference değerlerinde doğru exclusive sonucu test et.
- [x] Search horizon aşımı ile malformed expression hatasını ayır.
- [x] Unsatisfiable schedule'ın sonlu sürede tanımlı `CronSearchLimitError` döndürdüğünü test et.
- [x] Ardışık next-fire sonuçlarının monoton arttığını golden testlerle doğrula.

## 0.1.0 — Test, örnek ve belge

- [x] `clock_test.nox`, `trigger_test.nox`, `interval_test.nox`, `cron_test.nox` ve regression testlerini ekle.
- [x] Saf unit testlerde gerçek sleep ve gerçek sistem saatine bağımlılık bırakma.
- [x] Derlenen one-shot calculation, fixed-rate calculation ve UTC cron örneklerini ekle.
- [x] `docs/api.md`, `docs/time-semantics.md` ve `docs/cron.md` içeriklerini gerçek API ile güncelle.
- [x] `README.md` içine yalnızca 0.1.0'da gerçekten çalışan özellikleri koy.
- [x] `CHANGELOG.md` içine 0.1.0 değişikliklerini ve bilinen kısıtları yaz.

### `0.1.0` çıkış kapısı

- [x] Core testlerin tamamı fake clock/deterministik veriyle geçsin; gerçek sleep gerektirmesin.
- [x] Cron parser ve next-fire araması tüm belirlenmiş resource sınırlarını uygulasın.
- [x] LLVM ve QBE üzerinde saf testler geçsin.
- [x] Tüm public 0.1 API'leri belgeli, testli ve en az bir derlenen örnekle kanıtlı olsun.

---

# Phase 2 — Chronos `0.2.0`: manual-tick in-process scheduler

Amaç: Portable, uygulama tarafından sahiplenilen, senkron ve deterministik scheduler.

## Job modeli ve registry

- [x] Stable job ID, name, trigger, handler, enabled state ve bounded metadata modelini uygula.
- [x] Duplicate ID için açık error davranışı uygula; implicit replace yapma.
- [x] Add, inspect/list, enable, disable, remove ve pending schedule cancellation işlemlerini uygula.
- [x] Running job cancellation ile pending schedule cancellation ayrımını API ve belgede açık tut.
- [x] Job ID reuse davranışını, aktif run varken ambiguity yaratmayacak şekilde tanımla.
- [x] Job result/error summary retention sınırını uygula.
- [x] Executable closure/function pointer serialization yapma.

## Scheduler ve executor

- [x] `created`, `running`, `stopping`, `stopped`, `failed` lifecycle state'lerini uygula.
- [x] Start/stop idempotence veya state error davranışını test et.
- [x] External `now`/clock injection kullanan manual `tick`/`poll` akışını uygula.
- [x] Scheduling decision ile handler execution katmanlarını ayır.
- [x] İlk executor olarak inline/synchronous adapter uygula.
- [x] Kullanıcı handler'ı çalışırken scheduler iç koleksiyon lock/mutation state'ini elde tutma.
- [x] Callback içinden add/remove yapılmasını generation-checked due snapshot ile destekle.
- [x] Handler exception'ını job failure olarak kaydet; diğer job'ların dispatch'ini bozma.
- [x] Aynı due timestamp için deterministik dispatch sırası uygula.
- [x] Scheduler shutdown tamamlandıktan sonra yeni callback başlatılmadığını test et.

## Trigger integration

- [x] One-shot lifecycle: scheduled, due, completed ve retention davranışını uygula.
- [x] Fixed-rate recurring işlerin anchor'ını execution süresinden bağımsız koru.
- [x] Fixed-delay next run'ını gerçek completion timestamp'ından üret.
- [x] Fixed-delay failure/cancellation sonrası davranışı açıkça tanımla ve test et.
- [x] UTC cron trigger'ını parser sonucunu tekrar parse etmeden scheduler'a bağla.
- [x] Exact-boundary ve clock jump senaryolarını fake clock ile test et.

## Temel events ve gözlemlenebilirlik

- [x] `registered`, `scheduled`, `started`, `succeeded`, `failed`, `cancelled`, scheduler start/stop eventlerini uygula.
- [x] Event timestamp'lerinde scheduled ve actual değerleri ayır.
- [x] Duration ölçümünde monoton clock kullan.
- [x] Listener failure'ın scheduler state'ini bozmasını engelle.
- [x] Event ve error payload'larında secret/job argument sızıntısı olmamasını incele.

## Test, örnek ve belge

- [x] Registry, lifecycle, tick, cancellation, ordering, exception recovery ve reentrancy testlerini ekle.
- [x] Çok sayıda aynı anda due job senaryosunu test et.
- [x] `once`, `every`, `cron_utc`, `cancel` ve `poll` örneklerini gerçek API ile derle/çalıştır.
- [x] `docs/scheduler.md`, `docs/jobs.md`, `docs/concurrency.md` ve `docs/api.md` güncelle.
- [x] README'de manual tick'i portable/default mod olarak göster.
- [x] In-memory ve process restart'ta job kaybı sınırını görünür biçimde yaz.

### `0.2.0` çıkış kapısı

- [x] Scheduler unit testlerinin tamamı fake clock ile deterministik geçsin.
- [x] Handler hatası scheduler koleksiyon/state bütünlüğünü bozmuyor olsun.
- [x] Hidden thread, global scheduler, unbounded history veya import-time execution bulunmasın.
- [x] LLVM ve QBE manual scheduler/test/example sonuçları kaydedilmiş olsun.

---

# Phase 3 — Chronos `0.3.0`: bounded execution policies

Amaç: Misfire, overlap, retry ve shutdown davranışlarını açık ve sınırlı hale getirmek.

## Saf policy yapılandırma temeli

- [x] Misfire policy kind, grace, catch-up dispatch ve evaluation sınırlarını saf Nox tipleriyle doğrula.
- [x] `forbid` ve `queue_one` overlap kapasitelerini modelle; doğrulanmamış `allow` modunu reddet.
- [x] No-retry, fixed ve exponential retry yapılandırmasını toplam attempt sınırıyla modelle.
- [x] Exponential delay cap hesabının integer overflow üretmediğini test et.
- [x] Saf policy modülünü LLVM, QBE, freestanding testleri ve derlenen örnekle kanıtla.

## Misfire ve coalescing

- [x] `skip` ve grace-bounded `fire_once` policy'lerini scheduler dispatch'e bağla.
- [x] Bounded `catch_up` policy'sini scheduler dispatch'e bağla.
- [x] Misfire grace period birimini millisecond olarak açıkça tanımla.
- [x] `max_catch_up_count` ve catch-up work budget sınırlarını uygula.
- [x] Laptop sleep/uzun downtime benzeri büyük ileri saat sıçramasını fake clock ile test et.
- [x] Coalesced occurrence sayısını bounded event ve truncation bayrağıyla kaydet.
- [x] Catch-up'ın cron/fixed-rate anchor'ını değiştirmediğini test et.

## Overlap

- [x] Default `forbid` davranışını tüm trigger tiplerinde aynı şekilde uygula.
- [x] `queue_one` için en fazla tek pending occurrence tut.
- [x] `allow` yalnızca doğrulanmış concurrent executor ve açık `max_concurrent_runs` ile etkinleşsin; mevcut sürümde açıkça reddet.
- [x] Skipped overlap'ın execution count/misfire/history etkisini belge ve test et.
- [x] Per-job running count/state güncellemelerini aynı-thread reentrancy için doğrula; cross-thread güvenliği iddia etme.
- [x] Senkron executor'da anlamsız concurrency vaatlerinden kaçın.

## Retry ve failure

- [x] Default `no retry` davranışını uygula; desteklenmeyen retry konfigürasyonunu registration'da atomik reddet.
- [x] Bounded fixed-delay retry uygula.
- [x] Bounded exponential backoff ve maximum delay uygula.
- [x] Maximum attempt sınırı ve attempt count semantiğini tanımla.
- [x] Retry ile normal recurrence çakışmasını deterministik policy ile çöz.
- [x] Handler, scheduler, cancellation ve infrastructure failure kategorilerini ayır.
- [x] Permanently invalid schedule için retry çalıştırma.
- [x] Error summary ve execution history retention sınırlarını uygula.
- [x] Jitter için mevcut sürümde ihtiyaç olmadığına karar ver; doğrulanmış injectable deterministic RNG tasarımıyla sonraki backlog'a bırak.

## Shutdown ve opsiyonel background mode

- [x] Shutdown'ı drain-current olarak tanımla: aktif inline callback tamamlanır, sonraki callback başlamaz; force-immediate cancellation sunma.
- [x] Manual modun background task sahibi olmadığını ve bu nedenle yapay join/timeout API'si gerektirmediğini belge; aktif handler'ın bounded sürede kesilemediğini açıkça raporla.
- [x] Running work ownership'ini callback dönüşüne kadar koru; outcome ve terminal stopped event sırasını test et.
- [x] Nox 2.1.98 üzerinde `Channel.wait(ms)`, class-valued command channel ve bounded worker shutdown POC'lerini LLVM/QBE'de doğrula.
- [x] Tam Scheduler/Job ownership ve bounded request/response lifecycle henüz entegre olmadığı için bu sürümde manual tick ile kal; background mode'u desteklenmiyor olarak belge.
- [x] `sleep_ms` task-local davranışını Nox 2.1.98 ile yeniden doğrula; Chronos içinde sleep tabanlı background veya busy-loop oluşturma.
- [x] Execution timeout'u gerçek interruption/isolation kanıtlanmadığı için sunma ve NXL-006 ile takip et.

## Test, örnek ve belge

- [x] Misfire, catch-up cap, overlap, queue-one, retry/backoff/exhaustion ve shutdown testlerini ekle.
- [x] Policy kombinasyonları için regression matrisi ekle.
- [x] `retry` örneğini LLVM ve QBE üzerinde derle/çalıştır.
- [x] Background mode'un desteklenmediğini açıkça belge; yalnızca capability POC'sini iki backend'de derle/çalıştır.
- [x] `docs/policies.md`, `docs/scheduler.md`, `docs/concurrency.md`, API ve README güncelle.
- [x] Side-effecting job'lar için idempotency rehberi ekle; exactly-once vaat etme.

### `0.3.0` çıkış kapısı

- [x] Retry, catch-up, pending overlap, concurrency ve history için sınırsız yol kalmasın.
- [x] Shutdown testlerinde hidden hang veya shutdown sonrası callback görülmesin.
- [x] Desteklenmeyen cancellation/timeout/background davranışları dürüstçe işaretlenmiş olsun.

---

# Phase 4 — Chronos `0.4.0`: portability, performans ve API sağlamlaştırma

Amaç: Destek iddialarını gerçek backend/platform kanıtlarıyla eşleştirmek ve MVP API'sini release kalitesine getirmek.

## Backend ve platform matrisi

- [x] LLVM ve QBE tam test/örnek matrisini çalıştır: iki backend'de 20 test ve 16 örnek geçti.
- [x] Nox 2.1.111 üzerinde QBE cooperative scheduler, task-local sleep ve channel wake davranışını Phase 4 compatibility kaydıyla sabitle.
- [x] macOS arm64 için Nox/compiler/backend sürümleriyle gerçek yerel kanıt oluştur.
- [x] Linux x64/arm64, macOS arm64 ve Windows x64 için checksum-pinned Nox 2.1.111 ile gerçek GitHub Actions kanıtı oluştur.
- [x] Clock-bağımsız 11 core modülün LLVM ve QBE freestanding type-check matrisini çalıştır; `SystemClock` capability sınırını ayrıca doğrula.
- [x] Platform/backend sonuçlarını `docs/compatibility.md` içine tarih ve compiler sürümüyle kaydet.

## Performans ve kaynak sınırları

- [x] Cron parse ve dense/sparse next-fire benchmark'larını LLVM/QBE için ekle ve Nox 2.1.111 baseline'ını kaydet.
- [x] 100/1k/10k job için none-due, one-due ve all-due lookup benchmark'larını ekle.
- [x] Scheduler taramasını incele/ölç: internal millisecond loop yok; her application-driven tick tüm schedule'ları tarıyor ve mevcut registry lookup/sıralama yolu karesel büyüyor.
- [x] Ölçüm sonrası O(1) identity indexleri ve deterministic keyed sort uygula; 10k no-due iki optimize koşuda 0.04–0.11 ms olduğu için stale-entry riski taşıyan heap'i şimdilik ertele.
- [x] Wake latency, fixed-rate planned-anchor drift/observed lateness ve callback execution süresini ayrı ölç; timing-sensitive kaynakları CI'da yalnız type-check et.
- [x] 1.000 yürütmelik deterministic regression ile job metadata, event delivery, error summary ve history retention sınırlarını LLVM/QBE üzerinde test et.

## API ve entegrasyon

- [x] Public API yüzeyini küçült ve Stable/Experimental/Internal etiketlerini uygula; Nox görünürlük sınırını NXL-008 kanıtıyla kaydet.
- [x] Contract testleriyle public API davranışını sabitle; allowlist importları ve gözlemlenebilir davranışlar LLVM/QBE üzerinde doğrulansın.
- [x] Core bağımlılığı yaratmadan Nyx v0.29.0 ve Aether v0.12.0 request-polling integration örneklerini Nox 2.1.186 LLVM/QBE ile ayrı lock ve CI işinde doğrula.
- [x] Breaking 0.x değişikliklerini gerçek development snapshot sınırları, public replacement tablosu ve sürüm/tag dürüstlüğüyle migration guide ve changelog'a yaz.
- [x] Security review: parser/search complexity, secret leakage, callback authority, resource bounds ve arbitrary execution yollarını incele; SEC-001 token reflection ve SEC-002 global catch-up bütçesi bulgularını regression testleriyle kapat.
- [x] Tüm 16 executable örneği CI içinde LLVM ve QBE ile derle ve çalıştır.

### `0.4.0` çıkış kapısı

- [x] Uyumluluk tablosundaki her destek iddiasının çalışan CI veya kaydedilmiş test kanıtı olsun; diğer mimarileri açıkça unverified bırak.
- [x] Public MVP API'si contract testi, API/migration belgeleri ve boş core dependency listesiyle doğrulanmış olsun.
- [x] Benchmark sonuçları deterministic ordering ve lifecycle testleri korunarak optimize edilmiş, ölçülmüş ve kabul edilebilir sınırda olsun.

---

# Phase 5 — Chronos `0.5.x`: opsiyonel persistence — 2026-11-17 kullanıcı onayı alındı

Bu faz MVP'nin parçası değildir. Kullanıcı açıkça onaylamadan implementation başlatılmaz.

- [x] Store interface'i core scheduler'dan bağımsız, data-only definition ve compare-and-swap revision sözleşmesiyle tasarla.
- [x] İlk adapter olarak single-process/single-owner SQLite kullanımını değerlendir; scheduler entegrasyonundan ayrı tut.
- [x] Nox 2.1.111 SQLite open/reopen, explicit transaction, rollback ve parameterized query davranışını LLVM/QBE POC ile doğrula.
- [x] Closure/function pointer yerine handler key ve bounded serializable config'i gerçek SQLite adapter ile persist et.
- [x] Schema version ile job/handler/trigger/policy format version alanlarını ayır; yeni sürümleri fail-closed reddeden migration sınırını tasarla.
- [x] Definition create/update/delete için atomik CAS ve normal reopen davranışını test et. Commit sonucunun belirsiz kaldığı crash aralığını belgele.
- [x] Tek sahipli SQLite üzerinde UTC tek seferlik işler için at-most-once dispatch ve süreç sonlandırma testleri ekle.
- [x] UTC cron için kalıcı cursor, sınırlı misfire davranışı ve at-most-once process restart testlerini ekle.
- [x] UTC kalıcı teslim yollarını uygulama kontrollü `PersistentScheduler` yaşam döngüsüne bağla.
- [x] Corrupted row, unsupported record version ve unsupported schema senaryolarını adapter integration testinde doğrula.
- [x] Handler anahtarlarını uygulamaya ait sınırlı bir registry ile bağla. Bilinmeyen anahtarı hem bellekte hem SQLite tekrar açıldığında reddet.
- [x] UTC tek seferlik ve cron tetikleyicileri ile doğrulanmış politika yapılandırmasını v1 formatında kodla ve kayıtlı tanımdan iş oluştur.
- [x] İzlenen iş başına tek güvenli sonucu bellekte tut. Ham callback hatalarını ve execution history'yi saklama.
- [x] SQLite v2’de iş başına bir güvenli outcome sakla. Revision doğrulaması, silme, yeniden açma ve v1 migration rollback senaryolarını test et.
- [x] Secret değerleri yerine public alias saklayan uygulama örneğini ve SQLite sızıntı regresyonunu LLVM/QBE üzerinde doğrula. Uygulama kaynaklı opaque config alanlarının güven sınırını belgele.
- [x] Kalıcılık iddiasını süreç restart testiyle doğrulanan tek sahipli SQLite UTC teslim yollarıyla sınırla.

### `0.5.x` çıkış kapısı

- [x] Tek sahipli SQLite UTC kapsamındaki transaction, migration rollback, process crash ve recovery davranışları integration testleriyle doğrulansın.
- [x] Persistence kullanılmadığında core dependency-free/in-memory çalışsın.

Faz 5 geliştirme kapsamı tamamlandı. Sürüm etiketi ve yayın kullanıcı onayına bağlıdır. Power-loss, paylaşımlı yürütme ve kalıcı monotonic scheduling bu kapsamın dışındadır.

- [x] `24f970d` için [altı CI işinin tamamını](https://github.com/mburakmmm/chronos/actions/runs/45267286106) doğrula ve [0.5.0 yayın taslağını](docs/release-0.5.0.md) hazırla.
- [x] `b9bbba6` için [nihai CI koşusundaki altı işi](https://github.com/mburakmmm/chronos/actions/runs/45336722843) doğrula ve kullanıcı onayıyla [`v0.5.0` GitHub kaynak sürümünü](https://github.com/mburakmmm/chronos/releases/tag/v0.5.0) yayımla.

---

# Phase 6 — Chronos `0.6+`: ileri scheduling — bağımsız onay ve inceleme gerekir

## IANA timezone ve calendar

- [x] İlk dilim için [IANA ve DST prototip taslağını](docs/timezone-design.md) hazırla.

- [x] IANA tzdata 2026f arşivini checksum ile sabitle ve kaynak lisansını kaydet.
- [x] Üç bölgeli Nox prototipinde UTC adaylarını ve saat geçişi sınırlarını LLVM/QBE üzerinde doğrula.
- [x] Yerel Gregorian tarih ve saat alanlarını doğrula; açık sürüm eşleşmesi isteyen fixture sağlayıcısını LLVM/QBE üzerinde test et.
- [x] Yerel beş alanlı cron prototipinde fold seçimini, gap skip davranışını ve artan UTC sırasını doğrula.
- [x] Yerel cron prototipini FakeClock ile manuel scheduler'a bağla; fold, gap, UTC geri sıçraması, catch-up ve kapsama bitişini test et.
- [x] Prototipte açık, büyük/küçük harfe duyarlı IANA bölge adı, dört fold seçeneği ve gap için `skip` davranışını tanımla.
- [x] Lord Howe ile yarım saatlik güney yarımküre geçişlerini ve Kathmandu ile tarihsel 15 dakikalık dilim değişikliğini doğrula.
- [x] Sağlayıcıya açık bölge adı ve tzdata sürümü ver; prototipte makine locale’ından bölge türetme.
- [x] Tzdata değişiminde eski kayıtları sürüme sabitle; açık UTC kesim anı ve revision kontrollü geçişi SQLite yeniden açma testiyle doğrula.
- [x] Tek sahipli SQLite prototipinde Berlin’in iki fold anını ayrı çalıştır, yeniden açılışta ilkini tekrar oynatma ve kapsama bitişini kalıcılaştır. Nox 2.2.70 LLVM/QBE doğrulaması `scripts/verify_persistence.py` içinde.
- [x] Uygulamanın seçtiği IANA bölgelerini doğrulanmış 2026f arşivinden üret ve isteğe bağlı sağlayıcı ile `PersistentScheduler` üzerinden çalıştır.
- [x] Berlin fold’u sırasında commit öncesi ve sonrası süreç kesintisini, kapsama bitişini ve aynı tzdata sürümünün genişletilmiş tablosuyla açık yeniden başlatmayı LLVM/QBE’de doğrula.
- [x] Faz 6 mühendislik incelemesinde arşiv byte sınırını, doğrulanan snapshot’ın kullanılmasını ve hatalı kalıcı kayıtların sınıflandırılmasını regresyon testleriyle doğrula. [SEC-003–005](docs/security.md#phase-6-iana-and-persistence-review)
- [x] Kalıcı one-shot, UTC cron ve zoned cron için handler bağlı değilken pending/skip davranışını, çalışmaya uygun occurrence için revision’ın korunmasını doğrula.
- [x] Nox 2.2.126 pinine geç; yeniden adlandırılmış paket tüketimini, isteğe bağlı job politikası ve tamamlanma alanlarını, modül görünürlüğünü ve checkpoint’i iki backend’de doğrula.
- [x] Faz 6 bağımsız mimari ve güvenlik incelemesi geçildi. SEC-006 düzeltmesi `cfa03bb` ile LLVM/QBE üzerinde yeniden doğrulandı. [İnceleme sonucu](docs/security.md#independent-review-result)

## PostgreSQL ve dağıtık koordinasyon

- [ ] PostgreSQL store'u persistence katmanından ayrı değerlendir.
- [ ] Shared DB'nin tek başına distributed scheduler olmadığı sınırını koru.
- [ ] Lease, fencing token, atomic claim, clock skew ve crash recovery tasarımını bağımsız review'dan geçir.
- [ ] Concurrent claim, duplicate delivery ve network partition testleri olmadan dağıtık destek ilan etme.
- [ ] Delivery semantiğini en az bir kez/en çok bir kez olarak dürüstçe belgele; strict exactly-once kullanma.
- [ ] Redis/Kafka'yı core dependency yapma.

---

# Phase 7 — Chronos `1.0.0`: stabil sürüm

- [x] Faz 7 çalışma sırasını ve yayın kapılarını [yol haritasına](docs/roadmap.md) yaz.
- [x] Manuel scheduler için [1.0 Stable API kapsamını](docs/api.md#stable-surface-for-10) belirle.
- [x] API sözleşmesini ayrı Git tüketicisinde `chronos` ve `schedulelib` adlarıyla LLVM/QBE üzerinde çalıştır.
- [x] Manuel scheduler ve çekirdek zaman, tetikleyici, iş, politika ve olay API’sini 1.0 için Stable olarak dondur.
- [x] Harici tüketicide özel clock/trigger, tipli hata, olay zamanları ve tamamlanmayı temel alan fixed-delay sözleşmelerini doğrula.
- [x] Stable çekirdek ve Experimental SQLite/IANA API sözleşmelerini dış Git tüketicisinde doğrula. Optional sözleşme, SQLite CI işinde ayrı çalışıyor.
- [x] README gereksinimlerini doğrulanabilir one-shot, interval ve UTC cron örnekleriyle karşıla. Callback, DST ve süreç kapanışı sınırlarını yaz.
- [x] Mimari, API ve işletim belgelerini 1.0 çekirdek kapsamı ve deneysel uzantılarla eşleştir.
- [x] Manifesti, `CHANGELOG.md` dosyasını ve geçiş rehberini `1.0.0-rc.1` adayıyla eşleştir.
- [x] Temiz aday commit’i `b77f05c` ile Linux x64/arm64, macOS arm64 ve Windows x64 üzerinde LLVM/QBE doğrulamasını tamamla. Altı CI işi geçti. [Aday CI koşusu](https://github.com/mburakmmm/chronos/actions/runs/46927987029)
- [x] [Güvenlik incelemesini](docs/security.md#10-release-candidate-review) tamamla. Temiz `b77f05c` kopyasında kaynak sınırı, kapanış ve sentetik kimlik bilgisi izolasyonunu LLVM/QBE ile doğrula.
- [x] Bilinen platform, çalışma zamanı ve davranış sınırlarını yayın notunda listele.
- [x] [1.0 yayın notu taslağına](docs/release-1.0.0.md) destek kapsamını, geçiş adımlarını ve bilinen sınırları yaz.
- [x] `1.0.0` GitHub kaynak yayını için kullanıcı onayını al.
- [x] Nihai `1.0.0` commit’i `2e90c87` için altı CI işi geçti. `v1.0.0` kaynak sürümü yayımlandı. Etiket üzerinden `noxc fetch` ve örnek çalıştırma iki alias ve iki backend ile doğrulandı. [CI](https://github.com/mburakmmm/chronos/actions/runs/46946050875) · [GitHub Release](https://github.com/mburakmmm/chronos/releases/tag/v1.0.0)

### `1.0.0` çıkış kapısı

- [x] Desteklenen davranışları temiz yerel ortam ve CI’da doğrula. Komutları ve sabitlenmiş GitHub paket kurulumunu [yayın doğrulamasına](docs/release-1.0.0.md#verification) kaydet.
- [x] Destek kapsamı dışında kalan platform ve özellikleri yayın notunda listele.
- [x] 1.0 Stable yüzeyi için SemVer taahhüdünü ve geçiş politikasını kaydet.
- [x] Yayın için kullanıcı onayı alınmış olsun.

---

# 1.0 sonrası — arka plan yürütücüsü

- [x] Gerçek scheduler, job ve callback durumunu tek Nox görevinin içinde oluştur. Kapasitesi bir olan kanallarla tek çağıranlı add/remove/inspect, başlatma, durdurma ve task join davranışını LLVM/QBE’de doğrula. [Prototip](proofs/background_scheduler_ownership.nox)
- [x] UTC ve monoton zaman alanlarını ayrı tutarak bekleme süresini hesapla. Daha erken kayıt ve iptal worker’ı uyandırır. Zaman aşımında worker due işi dışarıdan `tick()` çağrısı olmadan yürütür. macOS arm64 üzerinde Nox 2.2.126 ve 2.2.174 ile LLVM/QBE’de doğrulandı. [Uyanma prototipi](proofs/background_scheduler_wake.nox)
- [x] Tek komutluk kabul sınırını, yanıt zaman aşımından sonra geç yanıtı, worker’ın sabit hata durumunu ve callback sırasında stop davranışını LLVM/QBE’de doğrula. [Yaşam döngüsü prototipi](proofs/background_scheduler_lifecycle.nox)
- [x] Gerçek saatli worker’ı deneysel API’ye bağla ve çalışan UTC/gecikme sözleşmesini doğrulama matrisine ekle. [Örnek](examples/background.nox) · [Paket sözleşmesi](proofs/background_api_contract.nox)
- [x] Deneysel worker commit’i `8816a39` için altı CI işini doğrula. Nox 2.2.126 ile LLVM/QBE, Linux x64 ve arm64, macOS arm64 ve Windows x64 üzerinde geçti. [CI koşusu](https://github.com/mburakmmm/chronos/actions/runs/47363566262/attempts/2)

# Ertelenen / kapsam dışı işler

Aşağıdaki maddeler açık bir ürün kararı olmadan aktif fazlara taşınmaz:

- [ ] Distributed workflow engine veya full task queue.
- [ ] İşletim sistemi cron replacement/service installer.
- [ ] REST admin API, dashboard veya network listener.
- [ ] Multi-worker remote execution.
- [ ] Business-day/complex calendar DSL.
- [ ] Shell string veya untrusted code execution.
- [ ] Exactly-once execution iddiası.
- [ ] Otomatik framework bağımlılığı.
- [ ] Sınırsız event/history/retry/catch-up kuyruğu.

---

# Her iş dilimi için zorunlu kontrol listesi

- [ ] Kapsam ve acceptance criteria yazıldı.
- [ ] Mevcut source/test durumu incelendi.
- [ ] Gerekli Nox primitive'i resmi belge, kaynak ve derlenen POC ile doğrulandı.
- [ ] Time semantics ve policy kararı açıklandı.
- [ ] En küçük coherent implementation tamamlandı.
- [ ] Deterministik unit testler eklendi.
- [ ] Gerekliyse sınırlı integration test eklendi.
- [ ] Nox formatter çalıştırıldı.
- [ ] Type-check/build/test/example komutları çalıştırıldı.
- [ ] LLVM/QBE farkı etkileniyorsa iki backend de test edildi.
- [ ] Clock jump, UTC/DST, cancellation, retry, overlap, resource ve secret review yapıldı.
- [ ] API docs, support matrix ve changelog güncellendi.
- [ ] Değişen dosyalar, komutlar, gerçek sonuçlar ve limitations sürüm kanıtına yazıldı.

## Sürüm kanıt şablonu

Her release kapatılırken aşağıdaki bölüm doldurulur:

```text
Sürüm:
Tarih:
Nox compiler:
Host/platform:
Backend'ler:
Değişen dosyalar:
Çalıştırılan komutlar:
Test sonuçları:
Derlenen/çalıştırılan örnekler:
Security/resource review:
Bilinen sınırlamalar:
Çıkış kapısı sonucu:
Kullanıcı onayı gereken sonraki adım:
```

## Resmi doğrulama kaynakları

- Nox deposu: <https://github.com/mburakmmm/nox-lang>
- Nox sitesi: <https://noxlang.com>
- Zaman API'si: <https://github.com/mburakmmm/nox-lang/blob/main/docs/stdlib/time.md>
- Concurrency: <https://github.com/mburakmmm/nox-lang/blob/main/docs/language/concurrency.md>
- Modüller ve paketler: <https://github.com/mburakmmm/nox-lang/blob/main/docs/language/modules.md>
- Paket formatı: <https://github.com/mburakmmm/nox-lang/blob/main/docs/tools/packages.md>
- Test sistemi: <https://github.com/mburakmmm/nox-lang/blob/main/docs/tools/testing.md>
- Backend farkları: <https://github.com/mburakmmm/nox-lang/blob/main/docs/tools/backends.md>

## 1.0 sonrası — Nox 2.9.0 geçişi

- [x] Nox 2.2.126 sonrasındaki sürüm değişikliklerini incele ve macOS arm64 üzerinde kurulu 2.9.0 derlemesini tanımla. [Sürüm denetimi](NOX_LIMITATIONS.md#nox-290-integration-audit--2026-12-11)
- [x] NXL-011–015 örneklerini LLVM/QBE ile çalıştır. Dışa aktarılan protokolü kullan ve listelenmeyen protokolün reddini doğrula. Kanıtları CI matrisine ekle.
- [x] Arka plan worker’ında doğrudan callback fabrikasını, manuel scheduler’da isteğe bağlı stop koşulunu ve örnekte doğrudan `await` sözdizimini kullan.
- [x] Dört resmi Nox arşivini SHA-256 ile sabitle. Windows’ta LLVM-MinGW kullan.
- [x] macOS arm64’te 21 test, 18 örnek, 21 çalışma zamanı kanıtı, 22 freestanding modül ve üç benchmark kaynak kontrolünü LLVM/QBE ile tamamla.
- [x] SQLite yeniden başlatma senaryolarını, iki Git tüketici alias’ını ve kilitli Nyx/Aether örneklerini Nox 2.9.0 ile LLVM/QBE üzerinde doğrula.
- [x] `674f262` commit’inde Linux x64/arm64, macOS arm64, Windows x64 ve iki ayrı entegrasyon işi Nox 2.9.0 ile geçti. [CI koşusu](https://github.com/mburakmmm/chronos/actions/runs/48777359280)

## Sıradaki aktif iş

Deneysel arka plan worker’ında yinelenen işleri mevcut tek sahipli yürütme modeliyle doğrula. [Arka plan API’si](docs/api.md#chronosbackground--experimental-unreleased)

- [ ] Örnek bir fixed-rate işi monoton saate bağla. Callback süresinin planlanan zamanı kaydırmadığını ve gecikmiş çalıştırmaların sınırlı kaldığını doğrula.
- [ ] Fixed-delay için ikinci çalışmanın ilk callback’in tamamlanma saatinden hesaplandığını doğrula.
- [ ] UTC cron için yeniden hesaplanan son teslim zamanını, saat sıçramalarını ve iptalden sonra yeni callback başlamadığını LLVM/QBE ile doğrula.
