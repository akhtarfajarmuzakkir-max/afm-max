# Firebase untuk Macca EKG (APK, iPhone, PWA)

- `fb-src.js` adalah sumber `www/fb.js`. Bundel ulang dengan:
  `npm i firebase@13.5.1 esbuild && npx esbuild fb-src.js --bundle --minify --format=iife --target=es2020 --outfile=../../www/fb.js`
- Konfigurasi tidak disimpan di repo. Isi secret repo `FIREBASE_CONFIG` dengan JSON berikut:
  `{"apiKey":"...","authDomain":"...","projectId":"...","appId":"...","admins":["UID_DOSEN"]}`
  Workflow menulisnya ke `www/firebase-config.js` saat build. File itu ada di `.gitignore`.
- `firestore.rules` ditempel di Firebase Console → Firestore Database → Rules, setelah `DOSEN_UID` diganti UID akun dosen.
- Tanpa secret, aplikasi tetap berjalan seperti biasa dan progres hanya tersimpan di perangkat.
