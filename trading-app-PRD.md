# PRD: AI Trading Automation App

**Document owner:** Personal project
**Status:** Draft — Ideation complete, pre-development
**Last updated:** Juni 2026

---

## 1. Latar Belakang & Problem Statement

Trading intraday manual (saham IDX, AS, dan forex) membutuhkan analisa cepat dan konsisten yang sulit dilakukan terus-menerus oleh satu orang — terutama karena:
- Forex 24/5 dan saham AS malam WIB, sulit dipantau manual sepanjang waktu
- Analisa kombinasi teknikal + news/fundamental butuh waktu yang tidak selalu tersedia real-time
- Keputusan trading manual rentan bias emosional (FOMO, revenge trading, dll)

**Problem yang ingin diselesaikan:** membangun sistem yang membantu memantau, menganalisa, dan (bertahap) mengeksekusi trading secara konsisten dan disiplin, tanpa mengorbankan kontrol risiko.

---

## 2. Goals & Non-Goals

### Goals
- AI dapat memberi rekomendasi trading (buy/sell/hold) berbasis analisa teknikal + kontekstual (news/fundamental/kalender ekonomi) secara real-time
- Sistem dapat berjalan semi-otomatis (human-in-the-loop) di fase awal, dan beralih ke full-otomatis hanya setelah lolos kriteria testing terukur
- Risk management terpasang sebagai hard limit di kode, bukan sekadar guideline
- Mendukung 3 asset class: saham IDX, saham AS, dan forex (MT5) — dibangun paralel
- Ada sistem evaluasi performa AI yang objektif (win rate, profit factor, drawdown) untuk dasar keputusan scale-up

### Non-Goals (di luar scope saat ini)
- Tidak ditujukan untuk mengelola dana orang lain (akan menyentuh regulasi OJK — di luar scope personal project ini)
- Tidak membangun UI publik/multi-tenant — single user
- Tidak menjamin profitabilitas — fokus PRD ini pada sistem & proses, bukan strategi trading yang "pasti untung"
- Eksekusi otomatis penuh untuk IDX tidak menjadi target (karena keterbatasan API broker lokal) — IDX tetap sinyal-only di execution layer

---

## 3. User & Use Case

**User:** satu orang (pemilik project), berperan sebagai:
- Trader yang menerima rekomendasi dan approve/reject (fase semi-auto)
- Administrator yang menentukan threshold risk management
- Reviewer performa AI secara periodik

**Use case utama:**
1. User menerima notifikasi rekomendasi trading via Telegram, lengkap dengan alasan & level keyakinan AI
2. User approve/reject, atau (di fase full-auto) sistem eksekusi otomatis dalam batas risk management yang ditentukan
3. User dapat menghentikan semua otomasi kapan saja (kill switch)
4. User mengevaluasi performa sistem secara periodik lewat dashboard/log

---

## 4. Functional Requirements

| ID | Requirement | Priority |
|---|---|---|
| FR-1 | Sistem dapat mengambil data harga & volume real-time/near-real-time untuk saham AS, IDX, dan forex (MT5) | Must |
| FR-2 | Sistem menghitung indikator teknikal (RSI, MACD, Bollinger Bands, ATR, ADX, volume spike) dari data harga | Must |
| FR-3 | Sistem memfilter kandidat trading berdasarkan indikator (Tier 1 scanner) sebelum dikirim ke analisa AI | Must |
| FR-4 | AI (Claude API) menganalisa kandidat dan mengeluarkan rekomendasi terstruktur (action, confidence, entry, SL, TP, reasoning) | Must |
| FR-5 | Sistem mengirim notifikasi rekomendasi ke user via Telegram | Must |
| FR-6 | User dapat approve/reject rekomendasi langsung dari Telegram (mode semi-auto) | Must |
| FR-7 | Sistem dapat eksekusi order otomatis ke broker (Alpaca untuk AS, MT5 untuk forex) setelah approval atau (fase full-auto) tanpa approval dalam batas risk limit | Must |
| FR-8 | Setiap order otomatis menyertakan stop loss & take profit (bracket order) | Must |
| FR-9 | Sistem menghitung position sizing otomatis berdasarkan parameter risk management (% balance, risk-per-pip untuk forex) | Must |
| FR-10 | Sistem memiliki circuit breaker harian (stop otomatis saat max loss/profit harian tercapai) | Must |
| FR-11 | Sistem memiliki kill switch manual yang dapat diaktifkan kapan saja via Telegram command | Must |
| FR-12 | Sistem melakukan sanity check sebelum tiap eksekusi (validasi harga, status instrumen, ukuran order) | Must |
| FR-13 | Sistem mencatat semua rekomendasi, keputusan, dan outcome ke database untuk evaluasi | Must |
| FR-14 | Sistem menyediakan backtesting engine dengan point-in-time simulation (anti look-ahead bias) | Must |
| FR-15 | Sistem mendukung mode paper trading (data real-time, eksekusi virtual) sebelum live | Must |
| FR-16 | Sistem menghasilkan metrik evaluasi performa (win rate, profit factor, max drawdown, sharpe ratio) per periode | Should |
| FR-17 | Sistem dapat membatasi/menonaktifkan averaging/layering order, dengan default OFF | Should |
| FR-18 | Sistem memberi sinyal manual (tanpa eksekusi otomatis) khusus untuk saham IDX | Must |
| FR-19 | Dashboard sederhana untuk melihat histori trade & performa AI | Should |
| FR-20 | Sistem dapat membedakan konteks prompt AI per asset class (saham vs forex) | Should |

---

## 5. Non-Functional Requirements

| ID | Requirement |
|---|---|
| NFR-1 | Sistem harus tetap berjalan kontinu (uptime tinggi) terutama setelah masuk fase live trading. Arsitektur: VPS Linux (Docker Compose, semua service kecuali MT5) + VPS Windows (MT5 terminal + bridge, minimal footprint) |
| NFR-2 | Latency dari sinyal terdeteksi sampai notifikasi terkirim harus cukup rendah untuk relevansi intraday (target: dalam hitungan detik–menit, bukan puluhan menit) |
| NFR-3 | Semua angka risk management harus terpusat & mudah diaudit (satu file config, bukan tersebar di kode) |
| NFR-4 | Sistem harus punya logging yang cukup detail untuk debug anomali (terutama kegagalan eksekusi atau sinyal AI yang aneh) |
| NFR-5 | Data sensitif (API key broker, Telegram token) tidak boleh hardcoded — gunakan environment variable/secrets management |
| NFR-6 | Reproducibility: pemanggilan AI untuk backtest harus menggunakan temperature rendah/0 agar hasil dapat dibandingkan antar run |

---

## 6. Success Metrics

Karena ini personal project tanpa target bisnis, "sukses" didefinisikan dari sisi **proses & keandalan sistem**, bukan profit semata:

| Metrik | Target |
|---|---|
| Jumlah trade tereksekusi & terevaluasi sebelum keputusan scale-up | Minimal 50–100 per fase testing |
| Win rate (acuan, bukan jaminan) | Konsisten di atas threshold yang ditentukan user |
| Profit factor | > 1.5 |
| Max drawdown aktual vs limit yang ditetapkan | Tidak pernah melebihi limit config (sinyal bahwa risk management bekerja) |
| Insiden anomali eksekusi tak terdeteksi | 0 (setiap anomali harus tercatat & teridentifikasi via logging) |
| Downtime sistem tak terjadwal (fase live) | Diminimalkan, dengan alert otomatis saat terjadi |

---

## 7. Milestones (High-Level)

| Fase | Output | Exit Criteria |
|---|---|---|
| M1 — Foundation | Project structure, config, db schema, data fetchers (1 asset class dulu: AS) | Data harga & indikator bisa ditarik & dihitung dengan benar |
| M2 — Risk & AI Core | `risk_manager.py`, `analyzer.py`, prompt templates | Unit test risk manager lulus; AI menghasilkan output terstruktur valid |
| M3 — Backtesting | Backtest engine dengan point-in-time simulation | Hasil backtest tidak mengandung look-ahead bias (tervalidasi manual) |
| M4 — Semi-Auto Live (Paper) | Notifikasi Telegram + approval flow + eksekusi paper trading (Alpaca) | Berjalan stabil 2-3 bulan, metrik di Bagian 6 tercapai |
| M5 — Forex (MT5) Paralel | Bridge MT5, prompt forex, risk parameter forex | Paper trading forex stabil, kriteria sama seperti M4 |
| M6 — IDX Signal-Only | Data fetcher IDX, sinyal manual (tanpa eksekusi otomatis) | Sinyal akurat & relevan, tervalidasi manual oleh user |
| M7 — Full-Auto (Modal Kecil) | Eksekusi otomatis tanpa approval, dalam batas risk limit | Hasil live modal kecil konsisten sesuai kriteria kelulusan |
| M8 — Scale Up | Peningkatan modal bertahap | Performa tetap konsisten di modal lebih besar |

---

## 8. Risks & Mitigations

| Risiko | Mitigasi |
|---|---|
| AI memberi sinyal salah karena misinterpretasi news/context | Human-in-the-loop di fase awal; confidence threshold; logging untuk review |
| Bug di risk manager menyebabkan eksposur tak terkendali | Unit test ekstensif khusus modul ini; sanity check berlapis sebelum eksekusi |
| API broker/data feed down saat posisi terbuka | Monitoring & alert otomatis; SL selalu aktif di level broker (bracket order), bukan dipantau software saja |
| Leverage forex memperbesar kerugian lebih cepat dari saham | Position sizing berbasis risk-per-pip; max drawdown protection wajib aktif |
| Backtest hasil "bagus" tapi tidak representatif (look-ahead/survivorship bias) | Point-in-time simulation; sertakan data delisting; transaction cost & slippage realistis |
| IDX tanpa API resmi → tergoda pakai cara unofficial | Dengan sengaja dibatasi sebagai signal-only di scope (lihat Non-Goals & FR-18) |
| Over-leverage psikologis setelah hasil bagus di paper trading | Aturan keras: live dimulai dari modal kecil (5-10%), tidak langsung scale meski paper trading bagus |

---

## 9. Out of Scope / Future Considerations

- Multi-user/produk komersial
- Eksekusi otomatis penuh untuk IDX (tunggu ketersediaan API resmi broker lokal)
- Strategi options/derivatives
- Mobile app native (cukup Telegram + dashboard web sederhana untuk saat ini)

---

## 10. Open Questions

- Broker forex final yang dipilih (mempengaruhi detail bridge MT5)
- Vendor data real-time IDX
- Threshold final tiap parameter risk management (sesuai toleransi risiko pribadi)
- Apakah averaging/layering order akan diaktifkan sama sekali, atau tetap off permanen

---

*PRD ini saling melengkapi dengan dokumen "Project Brief" dan "Spesifikasi Build (Vibe Coding)" yang sudah dibuat sebelumnya — PRD fokus pada apa & mengapa, spesifikasi build fokus pada bagaimana implementasinya.*
