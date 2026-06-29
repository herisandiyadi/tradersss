# Spesifikasi Build: AI Trading Automation App
**Dokumen acuan untuk vibe coding — berisi semua konteks yang dibutuhkan AI coding assistant untuk membangun aplikasi ini bertahap**

---

## 0. Cara Pakai Dokumen Ini

Dokumen ini dirancang untuk di-paste/reference ke AI coding assistant (Claude Code, Cursor, dll) per bagian, sesuai modul yang sedang dikerjakan. Urutan build yang disarankan:

1. Setup project structure & config
2. Data layer (fetchers + indicators)
3. Risk manager (paling kritis, harus solid sebelum lanjut)
4. AI analyzer
5. Backtesting engine
6. Notification (Telegram)
7. Execution layer per broker
8. Dashboard/logging

**Prinsip saat coding:** jangan lompat ke execution layer sebelum risk manager dan backtest engine matang dan ditest. Risk manager adalah modul yang paling tidak boleh ada bug.

---

## 1. Project Overview

Aplikasi personal untuk analisa & trading semi-otomatis (berkembang ke full-otomatis bertahap) dengan AI, mencakup:
- **Saham**: IDX + AS, gaya intraday/day trading
- **Forex**: via MetaTrader 5 (MT5), paralel dengan saham

**Mode operasi:**
- Fase awal: **semi-automation** — AI kasih rekomendasi, manusia approve sebelum eksekusi
- Fase lanjut: **full-automation** — hanya setelah lolos kriteria testing ketat (lihat Bagian 6)

**User:** personal, single user, bukan produk komersial.

---

## 2. Tech Stack

| Layer | Pilihan |
|---|---|
| Backend | Python 3.11+, FastAPI |
| Database | PostgreSQL (histori trade, rekomendasi, evaluasi) |
| Cache/state | Redis |
| Data saham AS | Alpaca Market Data API |
| Eksekusi saham AS | Alpaca Trading API (paper + live mode) |
| Data & eksekusi saham IDX | Manual (belum ada API resmi broker lokal) — sistem hanya kirim sinyal |
| Forex | MetaTrader 5, via `MetaTrader5` Python package |
| Forex hosting | VPS Windows khusus untuk MT5 terminal + bridge kecil (lihat Bagian 11) |
| Server utama | VPS Linux, semua service di-containerize via Docker Compose (lihat Bagian 11) |
| AI analysis | Claude API (Anthropic), structured JSON output |
| Indikator teknikal | `pandas-ta` atau `ta-lib` (dihitung di kode, bukan diminta ke LLM) |
| Notifikasi & kontrol | Telegram Bot API |
| Scheduling | APScheduler (atau Celery+Redis jika butuh lebih robust) |
| Hosting awal | VPS Linux kecil (DigitalOcean/Linode) untuk server utama |

---

## 3. Struktur Project

```
trading-app/
├── docker-compose.yml             # orchestrate semua service di VPS Linux
├── .env                           # API keys, DB creds — JANGAN commit ke git
├── .gitignore
├── backend/                       # core engine, jalan di VPS Linux (container)
│   ├── Dockerfile
│   ├── config.py                  # SEMUA angka risk management di sini, eksplisit & mudah diaudit
│   ├── main.py
│   ├── data/
│   │   ├── fetchers/
│   │   │   ├── equities_us.py     # Alpaca
│   │   │   ├── equities_idx.py    # vendor data IDX (to-decide)
│   │   │   └── forex_mt5.py       # client ke mt5_bridge_client, bukan langsung ke MT5
│   │   ├── economic_calendar.py   # rilis data makro, khusus forex
│   │   └── indicators.py          # RSI, MACD, Bollinger Bands, ATR, ADX, volume spike
│   ├── ai/
│   │   ├── analyzer.py            # call ke Claude API, parse output terstruktur, model routing
│   │   ├── prompts/
│   │   │   ├── equities_prompt.py
│   │   │   └── forex_prompt.py
│   │   └── cross_validation/      # future consideration, lihat Bagian 5.2
│   ├── execution/
│   │   ├── broker_alpaca.py
│   │   ├── mt5_bridge_client.py   # komunikasi ke bridge di VPS Windows
│   │   └── risk_manager.py        # position sizing, circuit breaker, sanity check — PALING KRITIS
│   ├── notification/
│   │   └── telegram_bot.py        # notifikasi + command kill switch (/stop, /pause)
│   ├── backtest/
│   │   └── engine.py              # point-in-time simulation, anti look-ahead bias
│   ├── db/
│   │   └── models.py              # schema: trades, recommendations, evaluations
│   └── tests/
│       └── ...                    # unit test wajib khusus untuk risk_manager.py
├── telegram-bot/                  # opsional: pisah jadi container sendiri jika ingin isolasi proses
│   ├── Dockerfile
│   └── bot.py
└── windows-bridge/                # jalan di VPS Windows, TIDAK di-container, sesederhana mungkin
    ├── mt5_bridge_server.py       # expose REST API kecil / listen message queue, pakai library MetaTrader5 resmi
    └── requirements.txt           # MetaTrader5, fastapi (mini), dll
```

---

## 4. Risk Management — Parameter Acuan (WAJIB diimplementasi sebagai default, bisa di-override per asset class di config.py)

> Catatan: ini bukan nasihat keuangan — ini prinsip manajemen risiko umum yang harus diimplementasikan sebagai *hard limit* di kode, bukan saran yang bisa diabaikan sistem.

### 4.1 Parameter Umum (semua asset class)

| Parameter | Nilai Default | Catatan |
|---|---|---|
| Max loss per trade | 0.5–1% dari balance | Setiap entry tunggal wajib punya batas rugi maksimal jelas |
| Stop loss per posisi | Selalu aktif, berbasis ATR | Tidak ada posisi tanpa SL — no exception |
| Max total exposure (semua posisi terbuka) | Maksimal 5% dari balance dalam risiko gabungan | Termasuk kalau ada averaging/multiple layer |
| Max drawdown protection | **ON**, ambang 10–15% | Begitu kena, sistem stop trading otomatis sampai direview manual |
| Target profit harian | ON, 2–5% dari balance | Begitu tercapai, sistem stop entry baru untuk hari itu (kunci profit) |
| Max loss harian (circuit breaker) | -3 sampai -5% dari balance | Begitu kena, stop otomatis untuk sisa hari |
| Max jumlah trade per hari | Ditentukan per strategi, cegah overtrading | — |
| Kill switch manual | Selalu tersedia via Telegram command | Override semua otomasi kapan saja |

### 4.2 Parameter Khusus jika Averaging/Layering Dipakai (defaultnya OFF, hanya aktifkan dengan sadar risiko)

| Parameter | Nilai Default (Moderat) | Jangan Pakai |
|---|---|---|
| On/Off Averaging Order | **false** (default aman) | — |
| Maksimal Layer Order (jika diaktifkan) | 2–3 | ❌ 20 (eksposur eksponensial) |
| Kelipatan lot per layer (jika diaktifkan) | 1.0–1.2x | ❌ 1.15x dengan 20 layer (kombinasi martingale berbahaya) |
| Filter kondisi averaging | Hanya saat range-bound terverifikasi (ADX rendah), bukan cuma filter ATR sederhana | — |
| Wajib bersamaan dengan | Max drawdown protection ON + total exposure cap independen | Averaging tanpa drawdown protection = ❌ dilarang di sistem ini |

### 4.3 Parameter Khusus Forex (leverage tinggi)

| Parameter | Catatan |
|---|---|
| Position sizing | Dihitung berbasis risk-per-pip, bukan persentase harga sederhana seperti saham |
| Cooldown setelah CloseAll | 5–15 menit (bukan 30 detik) — beri jeda reset kondisi market & sistem |
| Jam scan | 24/5 — perlu monitoring kontinu, beda dari saham yang punya jam bursa tetap |

### 4.4 Sanity Check Sebelum Setiap Eksekusi (wajib di `risk_manager.py`)
- Validasi harga wajar (deteksi anomali/glitch data)
- Cek saham/instrumen tidak sedang suspend/halted
- Cek ukuran order masuk akal relatif ke balance saat ini
- Cek tidak melebihi max total exposure sebelum order baru dikirim

---

## 5. AI Analysis — Spesifikasi Output

AI (Claude API) dipanggil di Tier 2 (setelah Tier 1 scanner memfilter kandidat). Output **wajib** terstruktur JSON, contoh schema:

```json
{
  "symbol": "string",
  "asset_class": "equity_us | equity_idx | forex",
  "action": "buy | sell | hold",
  "confidence": 0.0,
  "reasoning": "string (ringkas, alasan utama)",
  "suggested_entry": 0.0,
  "stop_loss": 0.0,
  "take_profit": 0.0,
  "risk_reward_ratio": 0.0
}
```

**Prompt per asset class beda konteks:**
- Saham: laporan keuangan, news perusahaan/sektor
- Forex: kalender ekonomi, sentimen kebijakan moneter bank sentral, kekuatan relatif dua mata uang dalam pair

**Catatan teknis:** gunakan temperature rendah/0 untuk konsistensi, terutama saat backtest (reproducibility).

### 5.1 Model Routing Strategy (Two-Pass Analysis)

Default ke model lebih murah, eskalasi ke model lebih kuat hanya saat benar-benar dibutuhkan — bukan semua kandidat butuh reasoning terdalam.

```
1. Semua kandidat → analisa cepat dengan Sonnet (default, murah)
2. Cek hasil: confidence ambigu (mis. 0.4–0.6) atau red flag kompleksitas?
3. Jika ya → re-run kandidat itu saja dengan Opus (verifikasi/deepen)
4. Confidence final = hasil dari Opus (override Sonnet)
```

**Trigger eskalasi ke model tier lebih tinggi (Opus):**
- Confidence preliminary dari Sonnet berada di rentang ambigu
- Ada multiple news/event yang saling bertentangan untuk simbol/pair yang sama
- Kondisi market ekstrem (volatilitas tinggi, news macro besar khusus forex)
- Potential position size besar relatif ke balance
- Mendekati/melebihi ambang circuit breaker harian

**Tier model (acuan saat ini, cek dokumentasi resmi untuk update harga/versi terbaru):**
| Tier | Model | Kapan dipakai |
|---|---|---|
| Pre-filter (opsional) | Haiku | Triase volume tinggi sebelum analisa lebih dalam (tambahkan hanya jika biaya jadi masalah nyata) |
| Default | Sonnet | Mayoritas analisa kandidat |
| Escalation | Opus | Sinyal ambigu, konteks kompleks/kontradiktif, posisi besar, atau titik kritis circuit breaker |

Implementasi: `select_model(context: dict) -> str` di `ai/analyzer.py`, dengan parameter context mencakup confidence preliminary, news_complexity, conflicting_signals, dan potential_position_size.

### 5.2 Future Consideration: Dual-Provider Adversarial Cross-Validation

> Status: **bukan untuk fase awal (M1-M4)**. Tambahkan setelah single-model system (Claude) stabil & tervalidasi lewat backtest + paper trading. Value-nya paling besar setelah ada data nyata soal jenis kesalahan yang sering terjadi dari satu model — itu yang menentukan seberapa ketat critique perlu dirancang.

**Tujuan:** menghindari false confidence dari sekadar "dua model setuju" (rawan groupthink/anchoring bias), dengan proses independen → kritik adversarial → arbitrasi berbasis kualitas argumen, bukan voting sederhana.

**Tahap 1 — Independent Analysis (wajib buta satu sama lain)**
- Model A (Sonnet/Claude) dan Model B (mis. GPT) menganalisa kandidat yang sama secara **paralel**, tanpa melihat hasil satu sama lain. Anchoring bias terjadi kalau salah satu "melihat" reasoning yang lain dulu.

**Tahap 2 — Cross-Critique (saling cari kelemahan, bukan cek persetujuan)**
- Tiap model diberi hasil model lain, diinstruksikan eksplisit untuk **mencari kelemahan** (asumsi keliru, data terlewat, confidence tidak proporsional dengan bukti) — bukan menilai apakah setuju.
- Prompt harus eksplisit melarang "asal setuju" dan meminta justifikasi spesifik kalau memang reasoning lain dinilai kuat.

**Tahap 3 — Arbitration (berdasar kualitas argumen, bukan jumlah suara)**

| Hasil Cross-Critique | Tindakan |
|---|---|
| Kedua model tetap pada posisi masing-masing, kritik tidak menemukan flaw nyata | Confidence naik |
| Salah satu model mengubah pendapat dengan alasan konkret | Pakai hasil revisi, catat alasan di log |
| Kritik menemukan flaw signifikan di kedua reasoning | Skip trade |
| Salah satu model "menyerah" tanpa argumen kuat | Tandai **suspicious agreement** — bukan tanda kebenaran |

**Tahap 4 (opsional, kasus high-stakes saja)** — Arbiter model ketiga (atau Opus) melihat kedua reasoning + hasil cross-critique, dengan instruksi eksplisit bahwa kedua analis sebelumnya bisa saja sama-sama salah.

**Heuristik deteksi "suspicious agreement" (programatik, bukan self-assessment model):**
- Reasoning length/specificity turun signifikan di tahap kritik dibanding analisa awal → indikasi tidak benar-benar mengevaluasi
- Confidence naik signifikan tanpa ada informasi baru di reasoning → red flag
- Response didominasi frasa setuju generik tanpa elaborasi spesifik → flag untuk review manual

**Struktur kode (saat fase ini dimulai):**
```
ai/
├── analyzer.py
├── cross_validation/
│   ├── independent_analysis.py   # Tahap 1 — wajib paralel, tidak saling lihat
│   ├── adversarial_critique.py   # Tahap 2 — prompt khusus "cari kelemahan"
│   ├── arbitration.py            # Tahap 3 — logic keputusan + suspicious agreement detector
│   └── arbiter_model.py          # Tahap 4 — opsional, model ketiga untuk kasus high-stakes
```

**Trade-off yang perlu diingat:** biaya API berlipat (independent + critique + arbitrasi = minimal 4-5 call per kandidat high-stakes vs 1 call di sistem single-model), kompleksitas normalisasi output antar provider, dan latency lebih tinggi kalau tidak dijalankan async/paralel dengan benar. Hanya diterapkan untuk kandidat yang masuk kriteria high-stakes (sama dengan trigger eskalasi di Bagian 5.1), bukan untuk semua kandidat.

---

## 6. Jalur Testing (Wajib, Tidak Bisa Dilewati)

```
Backtest (data historis, point-in-time simulation)
    ↓ lolos kriteria?
Paper Trading / Demo (real-time, virtual money) — minimal 2-3 bulan
    ↓ lolos kriteria + stabil di kondisi market berbeda?
Live modal kecil (5-10% dari rencana modal akhir)
    ↓ konsisten dalam periode panjang?
Scale up bertahap
```

### Kriteria Lulus per Tahap

| Kriteria | Standar Minimal |
|---|---|
| Jumlah sampel trade | 50–100 trade tereksekusi & terevaluasi |
| Win rate | Konsisten di atas threshold yang ditentukan |
| Profit factor | > 1.5 |
| Max drawdown | Dalam toleransi yang ditetapkan di config.py |
| Konsistensi waktu | Stabil di kondisi market berbeda (naik/turun/sideways), bukan cuma 1-2 minggu baik |
| Anomali eksekusi | Tidak ada sinyal AI "ngawur" yang lolos tanpa terdeteksi |

**Aturan:** gagal satu kriteria → kembali ke iterasi strategi, jangan dipaksa lanjut tahap berikutnya.

### Prinsip Backtest Engine
- **Point-in-time simulation** — AI/strategi hanya boleh akses data sampai `current_time` simulasi, tidak boleh "mengintip" data masa depan (look-ahead bias)
- Hindari survivorship bias (sertakan saham yang sudah delisting di data historis kalau memungkinkan)
- Masukkan biaya transaksi, spread, dan slippage realistis ke simulasi
- Forex: masukkan spread bid/ask — signifikan untuk strategi intraday

---

## 7. Roadmap Full Automation

1. **Fase 1 — Semi-auto**: kumpulkan data performa AI (rekomendasi vs keputusan vs outcome) selama beberapa bulan
2. **Fase 2 — Full-auto modal kecil**: setelah confidence terbangun dari data nyata, jalankan full-auto dengan modal terbatas + hard limit risk management aktif penuh
3. **Fase 3 — Scale up**: hanya jika hasil konsisten dalam periode panjang dengan jumlah trade valid secara statistik

---

## 8. Pertimbangan Risiko & Legal

- AS: algorithmic trading personal lewat API broker resmi adalah praktik umum & legal
- IDX: otomasi eksekusi tanpa API resmi berisiko melanggar ToS broker — sistem ini sengaja tidak melakukan itu, hanya kirim sinyal manual untuk IDX
- Forex leverage tinggi → risk management harus lebih konservatif dibanding saham
- Jika ke depannya aplikasi dipakai untuk mengelola dana orang lain, ini masuk ranah regulasi OJK — di luar scope project personal saat ini
- Dokumen ini adalah desain sistem & manajemen risiko teknis, bukan nasihat keuangan/investasi

---

## 9. Infrastruktur — Dual-VPS + Docker Compose

### 11.1 Pembagian Server

| Komponen | Tempat | Catatan |
|---|---|---|
| MT5 terminal + bridge | VPS Windows | Native, tanpa Wine/workaround — paling stabil untuk live trading |
| FastAPI backend (core engine) | VPS Linux (Docker container) | Scanner, AI analyzer, risk manager, semua logic Python |
| PostgreSQL | VPS Linux (Docker container) | Histori trade, rekomendasi, evaluasi |
| Redis | VPS Linux (Docker container) | Cache/state real-time |
| Telegram bot | VPS Linux (Docker container) | Notifikasi + kill switch, tidak ada keterikatan ke Windows |
| Web dashboard (frontend) | VPS Linux | Di-serve oleh FastAPI yang sama, atau static files |

**Prinsip:** Windows VPS dibuat **seminim mungkin** isinya (cuma MT5 + bridge) untuk menghemat biaya (VPS Windows lebih mahal dari Linux) dan memperkecil attack surface. Semua yang bisa jalan di Linux, jalankan di Linux.

### 11.2 Komunikasi Antar VPS

```
┌─────────────────────────────────┐         ┌──────────────────────────────────┐
│      VPS WINDOWS                │         │         VPS LINUX (Docker)        │
│                                  │         │                                   │
│  - MT5 Terminal                 │ ◄─────► │  - FastAPI (backend utama)       │
│  - mt5_bridge_server.py         │ network │  - PostgreSQL                    │
│    (pakai library resmi          │  call   │  - Redis                          │
│    MetaTrader5, expose REST API  │         │  - Telegram bot                  │
│    kecil / message queue)        │         │  - Web dashboard                 │
└─────────────────────────────────┘         └──────────────────────────────────┘
```

- Library resmi `MetaTrader5` Python **harus** jalan di mesin yang sama dengan terminal MT5 (Windows) — tidak bisa dipanggil langsung dari Linux.
- `mt5_bridge_server.py` di Windows expose endpoint kecil (REST API atau message queue) untuk: kirim data harga, terima instruksi order, kirim balik konfirmasi eksekusi.
- `mt5_bridge_client.py` di backend Linux memanggil bridge ini seperti memanggil service biasa — tidak perlu tahu detail MT5.
- **Keamanan koneksi antar VPS**: gunakan VPN/private networking antar instance (banyak provider cloud menyediakan ini) — jangan expose bridge API langsung ke internet publik tanpa otentikasi.

### 11.3 Docker Compose (VPS Linux)

```yaml
version: '3.8'

services:
  postgres:
    image: postgres:16
    environment:
      POSTGRES_DB: trading_app
      POSTGRES_USER: ${DB_USER}
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data
    restart: unless-stopped
    networks:
      - trading-net

  redis:
    image: redis:7-alpine
    volumes:
      - redis_data:/data
    restart: unless-stopped
    networks:
      - trading-net

  backend:
    build: ./backend
    depends_on:
      - postgres
      - redis
    environment:
      - DATABASE_URL=postgresql://${DB_USER}:${DB_PASSWORD}@postgres:5432/trading_app
      - REDIS_URL=redis://redis:6379
      - MT5_BRIDGE_URL=${MT5_BRIDGE_URL}
    env_file:
      - .env
    restart: unless-stopped
    networks:
      - trading-net
    ports:
      - "8000:8000"

  telegram-bot:
    build: ./telegram-bot
    depends_on:
      - backend
    env_file:
      - .env
    restart: unless-stopped
    networks:
      - trading-net

volumes:
  postgres_data:
  redis_data:

networks:
  trading-net:
    driver: bridge
```

### 11.4 Hal yang Perlu Diperhatikan

- **Resource VPS**: minimal 2GB RAM, idealnya 4GB+ untuk jalankan Postgres + Redis + backend + bot bersamaan, terutama karena backend juga memanggil AI API yang bisa agak berat di I/O.
- **Secrets**: semua API key (Claude, Alpaca, Telegram token, dll) di `.env`, **jangan commit ke git** — masukkan ke `.gitignore`.
- **Restart policy**: `restart: unless-stopped` di semua service supaya otomatis jalan lagi kalau VPS reboot atau container crash.
- **Healthcheck**: tambahkan health check per service supaya Docker bisa deteksi container yang "hidup tapi tidak responsif", bukan cuma cek proses jalan.
- **Logging**: di awal cukup `docker logs <container>` per service; pertimbangkan tools terpusat (Loki/Grafana) nanti kalau kompleksitas bertambah — tidak perlu di fase awal.
- **Backup**: volume PostgreSQL dibackup terpisah secara rutin (`docker exec` + `pg_dump`).

### 11.5 Opsi Alternatif untuk MT5 di Linux (Tidak Disarankan untuk Live)

| Opsi | Cocok untuk | Catatan |
|---|---|---|
| Wine | Development & backtest | Risiko bug spesifik versi, update bisa merusak compatibility |
| Docker + Wine + community REST wrapper | Development & paper trading awal | Bukan solusi resmi MetaQuotes, dependency ke maintainer komunitas |
| VM Windows di server yang sama | Alternatif jika ingin satu mesin fisik | Tetap butuh lisensi/resource Windows, secara esensial sama dengan punya VPS Windows terpisah |
| **VPS Windows asli** | **Live trading (uang asli)** | **Disarankan** — keandalan tertinggi, downtime MT5 saat live berarti posisi tidak terpantau |

**Aturan praktis:** boleh pakai Wine/Docker untuk hemat biaya di fase development & demo, tapi **wajib pindah ke VPS Windows asli sebelum live trading dengan uang asli** — banyak broker forex bahkan menyediakan VPS Windows gratis untuk klien dengan volume tertentu, worth dicek saat memilih broker.

---

## 10. Checklist Sebelum Mulai Coding

- [ ] Buat akun Alpaca (paper trading mode) untuk AS
- [ ] Riset & pilih vendor data IDX
- [ ] Pilih broker forex yang mendukung MT5 + buka demo account
- [ ] Setup VPS Windows untuk terminal MT5 + bridge (atau pakai demo lokal/Wine dulu untuk development awal)
- [ ] Setup VPS Linux + Docker Compose untuk backend/Postgres/Redis/Telegram bot
- [ ] Setup private networking/VPN antara VPS Windows dan VPS Linux
- [ ] Setup PostgreSQL + Redis (lokal/Docker untuk development)
- [ ] Buat bot Telegram, dapatkan token API
- [ ] Definisikan angka final di `config.py` sesuai toleransi risiko pribadi (max loss harian, max drawdown, dll dari Bagian 4)
- [ ] Siapkan Claude API key

---

## 11. Hal yang Masih Perlu Diputuskan (update terus dokumen ini seiring progress)

- [ ] Broker forex spesifik yang mendukung MT5
- [ ] Vendor data real-time IDX
- [ ] Threshold final per parameter risk management (sesuai toleransi risiko pribadi, bukan angka generik di atas)
- [ ] Apakah averaging/layering tetap dipakai atau full dimatikan

---

*Dokumen ini adalah blueprint teknis untuk development — bukan rencana investasi. Update sesuai progress riset, testing, dan keputusan yang diambil.*
