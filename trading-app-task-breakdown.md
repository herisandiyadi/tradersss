# Project Management & Task Breakdown: AI Trading Automation App

**Pelengkap dari:** PRD (`trading-app-PRD.md`) & Spesifikasi Build (`trading-app-vibe-coding-spec.md`)
**Tujuan dokumen ini:** memecah milestone (M1-M8) jadi task konkret yang bisa langsung dikerjakan/dilacak, dengan urutan, dependency, dan kriteria "selesai" yang jelas.

---

## Cara Pakai

- Setiap task punya **ID** (mis. `M1-T1`) untuk referensi cepat — bisa dipindah ke Notion/Trello/GitHub Projects/Linear kalau ingin tracking visual.
- Kolom **Depends on** menandakan task yang harus selesai dulu sebelum task itu dikerjakan.
- Kolom **Done when** adalah kriteria objektif "selesai" — jangan tandai selesai kalau kriteria ini belum terpenuhi.
- Urutan milestone **tidak boleh dilompat** untuk task yang bersifat fondasi (terutama M2 — risk manager). Task yang independen (mis. setup akun broker) bisa dikerjakan paralel kapan saja.

---

## Status Legend
`[ ]` Belum mulai · `[~]` Sedang dikerjakan · `[x]` Selesai · `[!]` Blocked

---

## M1 — Foundation

**Goal:** struktur project, config, data layer dasar untuk satu asset class (saham AS) bisa jalan.

| ID | Task | Depends on | Done when |
|---|---|---|---|
| M1-T1 | Setup repo + struktur folder (backend/, telegram-bot/, windows-bridge/) | - | Struktur sesuai Bagian 3 spesifikasi build, `git init` selesai | [x] |
| M1-T2 | Buat `config.py` dengan semua parameter risk management dari Bagian 4 spesifikasi build (sebagai default, belum final) | M1-T1 | Semua parameter di Bagian 4.1-4.3 terdaftar sebagai constant/variable, bisa di-override via env | [x] |
| M1-T3 | Setup `.env` + `.gitignore`, isi placeholder untuk semua API key yang dibutuhkan | M1-T1 | File `.env.example` ada di repo, `.env` asli tidak ter-commit | [x] |
| M1-T4 | Buat akun Alpaca (paper trading mode) | - | API key & secret didapat, bisa connect via SDK |
| M1-T5 | Setup PostgreSQL + Redis lokal (Docker, untuk development) | M1-T1 | `docker compose up` jalan, bisa connect dari Python | [x] |
| M1-T6 | Desain schema DB (`db/models.py`) — tabel trades, recommendations, evaluations | M1-T5 | Migration jalan tanpa error, bisa insert/query basic | [x] |
| M1-T7 | Implementasi `data/fetchers/equities_us.py` — tarik data harga & volume dari Alpaca | M1-T4 | Bisa fetch candle 1-5 menit untuk minimal 1 simbol, data tervalidasi manual (cocok dengan chart asli) | [x] |
| M1-T8 | Implementasi `data/indicators.py` — RSI, MACD, Bollinger Bands, ATR, ADX, volume spike | M1-T7 | Hasil indikator tervalidasi (bandingkan dengan TradingView/platform lain untuk simbol yang sama) | [x] |

**M1 Exit Criteria:** dapat menjalankan script yang fetch data 1 simbol AS dan menghitung semua indikator dengan benar.

---

## M2 — Risk & AI Core

**Goal:** modul paling kritis (risk manager) solid, AI analyzer menghasilkan output terstruktur valid.

| ID | Task | Depends on | Done when |
|---|---|---|---|
| M2-T1 | Implementasi `execution/risk_manager.py` — position sizing (% balance) | M1-T2 | Fungsi `calculate_position_size()` menghasilkan ukuran sesuai parameter config, unit test lulus untuk berbagai skenario balance | [x] |
| M2-T2 | Implementasi circuit breaker harian (max loss/profit) di risk manager | M2-T1 | Simulasi: begitu kerugian/profit harian melebihi ambang, fungsi `is_trading_allowed()` return False | [x] |
| M2-T3 | Implementasi sanity check sebelum eksekusi (Bagian 4.4 spesifikasi build) | M2-T1 | Unit test untuk tiap kondisi: harga anomali, instrumen suspend, order size tidak wajar, exposure cap | [x] |
| M2-T4 | **Unit test ekstensif khusus risk_manager.py** (coverage tinggi, edge case) | M2-T1, M2-T2, M2-T3 | Test coverage risk_manager.py minimal 90%, semua edge case dari Bagian 4 spesifikasi build punya test case |
| M2-T5 | Implementasi `ai/analyzer.py` — call Claude API dengan prompt dasar | M1-T8 | AI menerima data kandidat (harga + indikator), mengeluarkan response (belum perlu structured JSON di tahap ini) |
| M2-T6 | Definisikan & validasi schema output JSON (Bagian 5 spesifikasi build) | M2-T5 | AI mengeluarkan output yang selalu valid sesuai schema (action, confidence, entry, SL, TP, reasoning), tervalidasi dengan 20+ test case kandidat berbeda |
| M2-T7 | Implementasi `ai/prompts/equities_prompt.py` — template prompt khusus saham (fundamental, news) | M2-T6 | Prompt menghasilkan reasoning yang relevan & spesifik (review manual terhadap minimal 10 sampel) |
| M2-T8 | Implementasi model routing (`select_model()`, Bagian 5.1 spesifikasi build) | M2-T6 | Fungsi mengeluarkan model yang tepat sesuai kondisi confidence/kompleksitas yang didefinisikan |

**M2 Exit Criteria:** risk manager lulus semua unit test; AI analyzer menghasilkan rekomendasi terstruktur valid untuk kandidat saham AS.

---

## M3 — Backtesting Engine

**Goal:** backtest engine dengan point-in-time simulation, bebas look-ahead bias.

| ID | Task | Depends on | Done when |
|---|---|---|---|
| M3-T1 | Siapkan data historis harga (candle) untuk periode test (minimal 6-12 bulan, beberapa kondisi market) | M1-T7 | Data tersimpan & queryable per timestamp |
| M3-T2 | Siapkan data news/fundamental historis ter-timestamp | M3-T1 | Data news bisa di-query "sampai titik waktu X" tanpa leak data masa depan |
| M3-T3 | Implementasi `backtest/engine.py` — simulation loop point-in-time | M3-T1, M3-T2, M2-T6 | Loop berjalan, AI hanya menerima data ≤ current_time simulasi (tervalidasi dengan test khusus anti-leak) | [x] |
| M3-T4 | Implementasi simulasi eksekusi realistis (slippage, transaction cost) | M3-T3 | Hasil backtest mencerminkan biaya riil (bandingkan dengan/ tanpa cost untuk lihat dampaknya) | [x] |
| M3-T5 | Implementasi output metrics (win rate, profit factor, max drawdown, sharpe ratio) | M3-T3 | Dashboard/print metrics sesuai skema Bagian 6 PRD | [x] |
| M3-T6 | **Validasi manual: cek tidak ada look-ahead bias** | M3-T3, M3-T4 | Audit manual minimal 5 titik waktu acak — pastikan AI benar-benar tidak melihat data masa depan |
| M3-T7 | Jalankan backtest penuh untuk strategi awal, dokumentasikan hasil | M3-T4, M3-T5 | Laporan hasil backtest tersimpan, mencakup performa di kondisi market berbeda |

**M3 Exit Criteria:** hasil backtest valid (lolos audit anti-look-ahead) dan metrik terdokumentasi sebagai baseline.

---

## M4 — Semi-Auto Live (Paper Trading, Saham AS)

**Goal:** sistem jalan end-to-end secara real-time dengan eksekusi virtual, human-in-the-loop.

| ID | Task | Depends on | Done when |
|---|---|---|---|
| M4-T1 | Buat bot Telegram, dapatkan token API | - | Bot bisa kirim/terima pesan test | [x] |
| M4-T2 | Implementasi `notification/telegram_bot.py` — kirim rekomendasi + tombol approve/reject | M2-T6, M4-T1 | Notifikasi terkirim dengan format jelas (symbol, action, reasoning, confidence) | [x] |
| M4-T3 | Implementasi command kill switch (`/stop`, `/pause`) | M4-T2 | Command langsung menghentikan/menjeda eksekusi otomatis, tervalidasi | [x] |
| M4-T4 | Implementasi `execution/broker_alpaca.py` — eksekusi order paper trading + bracket order (SL/TP) | M2-T1, M1-T4 | Order paper trading berhasil dieksekusi dengan SL/TP terpasang, tervalidasi di dashboard Alpaca | [x] |
| M4-T5 | Integrasi end-to-end: scanner → AI → notifikasi → approval → eksekusi → logging | M4-T2, M4-T4, M1-T6 | Sistem berjalan dari sinyal sampai eksekusi tanpa intervensi kode manual |
| M4-T6 | Setup scheduler (APScheduler) untuk scan kontinu selama jam bursa AS | M4-T5 | Scanner jalan otomatis sesuai jadwal, tidak perlu trigger manual |
| M4-T7 | Jalankan paper trading minimal 2-3 bulan, monitoring harian/mingguan | M4-T6 | Data 50-100 trade terkumpul, dicatat di DB |
| M4-T8 | Evaluasi hasil terhadap kriteria kelulusan (Bagian 6 spesifikasi build) | M4-T7 | Win rate, profit factor, max drawdown dihitung & dibandingkan dengan threshold |

**M4 Exit Criteria:** lolos kriteria kelulusan di atas, sistem terbukti stabil tanpa bug eksekusi selama periode testing.

---

## M5 — Forex (MT5) Paralel

**Goal:** jalur forex jalan paralel dengan saham, termasuk infra dual-VPS.

| ID | Task | Depends on | Done when |
|---|---|---|---|
| M5-T1 | Pilih broker forex yang mendukung MT5 + buka demo account | - | Akun demo aktif, terhubung ke MT5 terminal |
| M5-T2 | Setup VPS Windows (atau Wine/Docker untuk development awal — lihat Bagian 9.5 spesifikasi build) | M5-T1 | MT5 terminal jalan & login ke demo account |
| M5-T3 | Implementasi `windows-bridge/mt5_bridge_server.py` | M5-T2 | Bridge bisa kirim data harga & terima instruksi order dari luar (test manual via curl/Postman) |
| M5-T4 | Implementasi `execution/mt5_bridge_client.py` di backend Linux | M5-T3 | Backend bisa fetch data & kirim order via bridge, tervalidasi end-to-end |
| M5-T5 | Setup private networking/VPN antara VPS Windows & Linux | M5-T2, M1-T5 | Koneksi antar VPS tidak terekspos ke internet publik tanpa otentikasi |
| M5-T6 | Implementasi `data/economic_calendar.py` | - | Data rilis ekonomi (NFP, suku bunga, dll) ter-timestamp & bisa di-query |
| M5-T7 | Implementasi `ai/prompts/forex_prompt.py` | M5-T6 | Prompt menghasilkan reasoning relevan untuk forex (kebijakan moneter, kekuatan relatif pair) |
| M5-T8 | Sesuaikan risk manager untuk forex (risk-per-pip, leverage) | M2-T1 | Position sizing forex dihitung benar berdasarkan risk-per-pip, tervalidasi dengan unit test |
| M5-T9 | Jalankan paper/demo trading forex minimal 2-3 bulan | M5-T4, M5-T7, M5-T8 | Data 50-100 trade terkumpul untuk forex |
| M5-T10 | Evaluasi hasil terhadap kriteria kelulusan | M5-T9 | Sama seperti M4-T8, khusus untuk forex |

**M5 Exit Criteria:** jalur forex lolos kriteria kelulusan yang sama dengan saham, infra dual-VPS terbukti stabil.

---

## M6 — IDX Signal-Only

**Goal:** sinyal untuk saham IDX, tanpa eksekusi otomatis (sesuai keterbatasan API broker lokal).

| ID | Task | Depends on | Done when |
|---|---|---|---|
| M6-T1 | Riset & pilih vendor data real-time IDX | - | Sumber data dipilih, biaya & limitasi diketahui |
| M6-T2 | Implementasi `data/fetchers/equities_idx.py` | M6-T1 | Data harga & volume IDX bisa ditarik dengan benar |
| M6-T3 | Adaptasi AI analyzer & prompt untuk konteks saham IDX | M2-T6, M6-T2 | Rekomendasi dihasilkan untuk simbol IDX dengan reasoning relevan |
| M6-T4 | Notifikasi Telegram khusus IDX — jelas berlabel "manual execution required" | M4-T2, M6-T3 | User menerima sinyal lengkap dengan instruksi manual, tanpa tombol eksekusi otomatis |
| M6-T5 | Validasi akurasi sinyal IDX secara manual oleh user dalam periode tertentu | M6-T4 | User mengonfirmasi sinyal relevan & dapat ditindaklanjuti |

**M6 Exit Criteria:** sinyal IDX terbukti relevan dan dapat dipakai sebagai referensi keputusan manual.

---

## M7 — Full-Auto (Modal Kecil)

**Goal:** eksekusi otomatis tanpa approval manual, dalam batas risk limit, modal kecil (saham AS dan/atau forex — sesuai mana yang lebih siap).

| ID | Task | Depends on | Done when |
|---|---|---|---|
| M7-T1 | Review ulang seluruh parameter risk management berdasarkan data nyata dari M4/M5 | M4-T8, M5-T10 | Threshold final ditetapkan di `config.py`, didokumentasikan alasannya |
| M7-T2 | Implementasi mode "full-auto" — bypass approval Telegram, eksekusi langsung dalam limit | M4-T5, M7-T1 | Toggle mode semi-auto/full-auto berfungsi, tervalidasi di environment demo dulu |
| M7-T3 | Stress test kill switch & circuit breaker di mode full-auto | M7-T2 | Simulasi kondisi ekstrem (rugi beruntun, dll) memicu stop otomatis dengan benar |
| M7-T4 | Live dengan modal kecil (5-10% dari rencana modal akhir) | M7-T3 | Modal kecil dialokasikan, sistem berjalan live dengan monitoring ketat |
| M7-T5 | Monitoring harian intensif selama periode live awal | M7-T4 | Log & alert dicek tiap hari, anomali tercatat & dianalisis |
| M7-T6 | Evaluasi hasil terhadap kriteria kelulusan dalam periode panjang | M7-T5 | Kriteria Bagian 6 PRD terpenuhi secara konsisten, bukan cuma sesaat |

**M7 Exit Criteria:** hasil live modal kecil konsisten sesuai kriteria kelulusan dalam periode yang cukup panjang (bukan hanya beberapa minggu).

---

## M8 — Scale Up

**Goal:** peningkatan modal bertahap dengan performa tetap konsisten.

| ID | Task | Depends on | Done when |
|---|---|---|---|
| M8-T1 | Tetapkan kriteria & jadwal scale-up bertahap (mis. naik X% modal setiap periode evaluasi) | M7-T6 | Kriteria scale-up terdokumentasi, disetujui sebelum eksekusi |
| M8-T2 | Naikkan modal bertahap sesuai kriteria | M8-T1 | Modal dinaikkan sesuai jadwal, hanya jika kriteria terpenuhi |
| M8-T3 | Monitoring berkelanjutan & review periodik performa | M8-T2 | Dashboard performa diperiksa rutin, evaluasi terdokumentasi tiap periode |
| M8-T4 | (Opsional) Evaluasi penambahan fitur lanjutan — dual-provider cross-validation (Bagian 5.2), dashboard web lebih lengkap | M8-T3 | Diputuskan berdasarkan kebutuhan nyata, bukan dibangun "karena keren" |

**M8 Exit Criteria:** modal mencapai target akhir (atau ditahan di level tertentu) dengan performa tetap dalam toleransi risiko yang ditetapkan.

---

## Dependency Map (Ringkas)

```
M1 (Foundation)
  └─→ M2 (Risk & AI Core) ── WAJIB solid sebelum lanjut
        └─→ M3 (Backtesting)
              └─→ M4 (Semi-Auto Live, Saham AS) ──┐
                                                    ├─→ M7 (Full-Auto Modal Kecil) → M8 (Scale Up)
        └─→ M5 (Forex Paralel, bisa mulai setelah M2 selesai) ──┘
        └─→ M6 (IDX Signal-Only, independen, bisa kapan saja setelah M2)
```

**Catatan:** M5 dan M6 bisa dikerjakan paralel dengan M3/M4 kalau ada waktu/resource lebih (mis. riset vendor data IDX atau pemilihan broker forex bisa dilakukan kapan saja tanpa menunggu M4 selesai) — tapi **M7 tidak boleh mulai** sebelum M4 (dan idealnya M5) selesai dengan hasil yang lolos kriteria.

---

## Tracking Sederhana (Contoh Format)

Kalau belum mau pakai tools eksternal (Notion/Trello/Linear), tabel ini bisa dipakai langsung sebagai tracker manual — copy ke spreadsheet atau update di dokumen ini:

| Task ID | Status | Tanggal Mulai | Tanggal Selesai | Catatan |
|---|---|---|---|---|
| M1-T1 | [ ] | | | |
| M1-T2 | [ ] | | | |
| ... | | | | |

---

## Prinsip Kerja Selama Implementasi

1. **Jangan lompat fase** — terutama jangan mulai M7 (full-auto) sebelum M4 benar-benar lolos kriteria kelulusan dengan data nyata.
2. **Risk manager (M2) adalah fondasi** — bug di sini berdampak ke semua fase selanjutnya. Alokasikan waktu testing lebih untuk modul ini dibanding modul lain.
3. **Dokumentasikan keputusan**, terutama saat ada penyesuaian threshold/parameter risk management — update `config.py` dan catat alasannya (bisa di commit message atau changelog terpisah).
4. **Update dokumen ini seiring progress** — tandai task selesai, tambahkan task baru kalau ada kebutuhan yang muncul saat development (umum terjadi, terutama di M3-M5).

---

*Dokumen ini saling melengkapi dengan PRD (apa & mengapa) dan Spesifikasi Build/Vibe Coding (bagaimana implementasi teknis). Gunakan ketiganya bersamaan saat development.*
