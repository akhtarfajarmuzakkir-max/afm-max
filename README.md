# Macca EKG

**Membaca Cepat, Tepat, dan Pintar EKG**

Proyek aplikasi Macca EKG untuk Android, iOS, dan web (PWA). Isi aplikasinya sama dengan versi web di Claude: latihan irama, EKG 12 lead, kasus klinis, diagnosis banding, atlas, evaluasi pre/post-test, validasi pakar, dan metode 8 langkah. Semua berjalan offline di perangkat.

## Isi folder

| Folder/berkas | Fungsi |
|---|---|
| `www/` | Aplikasi web lengkap (HTML, font lokal, ikon, manifest PWA, service worker untuk offline) |
| `android/` | Proyek Android Studio (Capacitor 7) |
| `ios/` | Proyek Xcode (Capacitor 7, CocoaPods) |
| `assets/` | Ikon dan splash sumber; jalankan `npm run assets` setelah mengganti |
| `.github/workflows/` | Build otomatis di GitHub: APK/AAB Android, cek kompilasi iOS, dan situs PWA |
| `design/` | SVG sumber ikon dan splash |

## Tiga cara membagikan aplikasi

### A. Web yang bisa dipasang (PWA): iOS dan Android, gratis, paling cepat
1. Unggah proyek ke repositori GitHub, lalu aktifkan **Settings → Pages → Source: GitHub Actions**.
2. Alur kerja `pages.yml` menerbitkan folder `www/` ke `https://<akun>.github.io/<repo>/`.
3. Pengguna membuka tautan itu:
   - **iPhone (Safari):** tombol Bagikan → *Tambahkan ke Layar Utama*.
   - **Android (Chrome):** menu ⋮ → *Instal aplikasi*.
4. Setelah dibuka sekali, aplikasi tetap bisa dipakai tanpa internet.

### B. File APK Android untuk uji coba (gratis)
1. Setiap push ke cabang `main`, alur kerja `android.yml` menghasilkan `MaccaEKG-uji-coba.apk` di tab **Actions → Build Android → Artifacts**.
2. Kirim APK ke mahasiswa. Di HP mereka: izinkan *Instal aplikasi tidak dikenal*, lalu buka file APK.
3. Membuat tag `v1.0.0` akan menaruh APK dan AAB di halaman **Releases** sebagai tautan unduhan tetap.

### C. Play Store dan App Store (resmi)
**Google Play** (biaya pendaftaran sekali, USD 25)
1. Buat kunci unggah sekali saja dan simpan baik-baik:
   `keytool -genkeypair -v -keystore upload.jks -alias macca -keyalg RSA -keysize 2048 -validity 10000`
2. Di GitHub: **Settings → Secrets → Actions**, tambahkan `ANDROID_KEYSTORE_BASE64` (isi `base64 upload.jks`), `ANDROID_KEYSTORE_PASSWORD`, `ANDROID_KEY_ALIAS` (`macca`), dan `ANDROID_KEY_PASSWORD`.
3. Jalankan ulang `android.yml`; unggah `MaccaEKG-playstore.aab` ke Play Console.
4. Siapkan kebijakan privasi, deskripsi, tangkapan layar, dan isi kuesioner rating konten serta keamanan data.

**Apple App Store** (Apple Developer Program, USD 99 per tahun)
1. Butuh Mac dengan Xcode (atau layanan CI macOS dengan sertifikat Apple).
2. `npm ci && npx cap sync ios && npx cap open ios`
3. Di Xcode: pilih Team, ubah Bundle Identifier bila perlu (`id.ac.unhas.fk.maccaekg`), lalu **Product → Archive → Distribute App** ke TestFlight/App Store.
4. Catatan peninjauan Apple: aplikasi yang hanya membungkus situs web bisa ditolak (pedoman 4.2). Macca EKG berjalan offline dengan konten interaktif sendiri, jadi peluangnya baik; sebutkan hal ini di catatan peninjauan.

## Menjalankan secara lokal
```
npm ci
npx cap sync
npx cap open android   # Android Studio
npx cap open ios       # Xcode (di Mac)
```
Untuk mengubah isi aplikasi, edit `www/index.html`, lalu `npx cap sync`.

## Perbedaan dengan versi web di Claude
- **Pre-test/post-test dan validasi pakar** di aplikasi seluler tersimpan di perangkat masing-masing. Peserta menekan *Salin hasil* dan mengirimkannya ke dosen. Dashboard dosen dan rekap CVI otomatis hanya ada di versi web Claude, karena versi itu yang memakai basis data bersama.
- Untuk sinkronisasi hasil di aplikasi seluler, perlu server sendiri (misalnya Firebase atau Supabase) pada tahap berikutnya.

## Identitas aplikasi
- Nama: Macca EKG (*macca* = pintar dalam bahasa Bugis; juga singkatan **M**emb**ac**a **C**ep**a**t)
- ID aplikasi: `id.ac.unhas.fk.maccaekg`
- Warna utama: marun `#4a0d18`, aksen kuning `#ffc60b`
