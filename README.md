# Memoris · @memorisdotid
Mulai dari AGENTS.md, profil.md dan FLOW.md. Jadwal Senin, Rabu dan Jumat memakai Asia/Jakarta. Penjadwal eksternal harus memakai environment memo.carousel dan direktori akar repo. Pastikan penyimpanan runs/ dan bukti kirim bertahan antarsesi.

## Uji Discord
Gunakan Python 3 dan curl di environment yang menyediakan DISCORD_BOT_TOKEN.
- python3 discord_flow.py check . memeriksa akses baca.
- python3 send_preview.py mengirim tujuh JPEG dan caption Doorway Effect v8 dalam satu pesan tes. Jangan ulangi jika hasil meragukan.

## Produksi
Panduan Canva di FLOW.md menggunakan konektor terpisah. Instagram perlu IG_VERSION, IG_TOKEN, tautan media HTTPS dan QA final. Draf lokal tidak siap terbit. Jangan simpan kredensial atau riwayat pesan di git.

Dari root repo jalankan python3 check_instagram.py dengan IG_TOKEN Facebook dan IG_VERSION=v27.0 untuk memeriksa identitas dan kuota lewat GET saja. Hasil ini belum membuktikan publikasi berhasil.
