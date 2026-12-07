# Graveyard — backtester koin launchpad Solana BEBAS survivorship bias (Long Tail track Trading & Financial Markets, ≤15 Des 23:59 UTC, target 13 Des)

## Temuan inti (7 Des malam, data LULUS 15 Okt–7 Des 2026, 5.213 token pump.fun lulus, tick 90 menit pertama + snapshot CoinGecko 2 Des)
Strategi sama (beli saat terdeteksi lulus, jual 90 menit / TP 2x–SL -50%):
| Semesta uji | n | hold-90m rata2 | median | menang | TP2x/SL50 rata2 |
|---|---|---|---|---|---|
| SEMUA token lulus (bebas bias) | 5.213 | -39,2% | -84,6% | 13% | -8,4% |
| hanya yang kini terdaftar sebagai coin CoinGecko | 67 | +336,2% | +117,7% | 78% | +49,2% |
| hanya yang masih hidup (reserve ≥$10k) | 92 | +283,5% | +46,5% | 64% | +39,6% |
| vol 24 jam > 0 | 1.554 | +28,9% | -57,7% | 29% | +13,4% |
→ Backtest dari daftar token "yang ada hari ini" membalik tanda hasil: -39% jadi +336%. 1,3% token lulus yang bertahan menipu semua backtest biasa.

## Produk
1. Library + CLI `graveyard`: dataset semua token lulus (termasuk yang mati) + mesin backtest aturan masuk/keluar; setiap hasil WAJIB ditampilkan berdampingan "semesta bebas bias vs semesta survivor" (angka bias).
2. CoinGecko: status hidup/mati hari ini (tokens/multi, pools, ohlcv utk survivor setelah 90 menit) + refresh snapshot terbaru.
3. Halaman web statis (GitHub Pages) "Survivorship Bias Meter" + 3–4 strategi contoh; video ≤3 mnt.
4. Validasi jujur: pembagian kronologis (Okt–Nov latih / Des uji), biaya slippage+fee, peringatan bukan saran keuangan.
## Sisa: snapshot CoinGecko ulang (semua 5.9k mint), engine, halaman, video, submit (akun Superteam Gilang; satu proyek = satu track ≠ LaunchLens).
