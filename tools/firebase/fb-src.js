// Sumber www/fb.js (dibundel dengan esbuild). Konfigurasi dibaca dari window.MACCA_FB (www/firebase-config.js, dibuat saat build dari secret repo).
import {initializeApp} from 'firebase/app';
import {connectAuthEmulator,initializeAuth,indexedDBLocalPersistence,browserLocalPersistence,browserPopupRedirectResolver,GoogleAuthProvider,signInWithPopup,
  signInWithEmailAndPassword,createUserWithEmailAndPassword,sendPasswordResetEmail,updateProfile,onAuthStateChanged,signOut} from 'firebase/auth';
import {connectFirestoreEmulator,initializeFirestore,doc,setDoc,collection,onSnapshot,serverTimestamp,getDocs,getDoc,query,limit} from 'firebase/firestore';
let app,auth,db;
const MSG={'auth/invalid-credential':'Email atau kata sandi salah.','auth/wrong-password':'Email atau kata sandi salah.','auth/user-not-found':'Akun belum terdaftar.',
  'auth/email-already-in-use':'Email ini sudah terdaftar. Pilih Masuk.','auth/weak-password':'Kata sandi minimal 6 karakter.','auth/invalid-email':'Format email tidak valid.',
  'auth/popup-closed-by-user':'Jendela login ditutup.','auth/popup-blocked':'Jendela login diblokir peramban.','auth/network-request-failed':'Tidak ada koneksi internet.',
  'auth/too-many-requests':'Terlalu banyak percobaan. Coba lagi beberapa menit lagi.','auth/operation-not-allowed':'Metode login ini belum diaktifkan dosen di Firebase.'};
const err=e=>{const x=new Error(MSG[e?.code]||'Gagal: '+(e?.code||e?.message||'tidak diketahui'));x.code=e?.code;throw x};
window.MaccaFB={
  init(cfg){app=initializeApp(cfg);auth=initializeAuth(app,{persistence:[indexedDBLocalPersistence,browserLocalPersistence],popupRedirectResolver:browserPopupRedirectResolver});
    db=initializeFirestore(app,{});if(cfg.emulator){connectAuthEmulator(auth,'http://'+cfg.emulator+':9099',{disableWarnings:true});connectFirestoreEmulator(db,cfg.emulator,8080)}return true},
  onUser:cb=>onAuthStateChanged(auth,u=>cb(u?{uid:u.uid,name:u.displayName||'',email:u.email||''}:null)),
  google:()=>signInWithPopup(auth,new GoogleAuthProvider()).catch(err),
  emailIn:(e,p)=>signInWithEmailAndPassword(auth,e,p).catch(err),
  emailUp:async(e,p,name)=>{try{const c=await createUserWithEmailAndPassword(auth,e,p);if(name)await updateProfile(c.user,{displayName:name})}catch(x){err(x)}},
  reset:e=>sendPasswordResetEmail(auth,e).catch(err),
  out:()=>signOut(auth),
  // Dosen dikenali dari aturan keamanan: hanya akun dosen yang boleh membaca seluruh koleksi.
  canReadAll:()=>getDocs(query(collection(db,'progres'),limit(1))).then(()=>true,()=>false),
  getMine:uid=>getDoc(doc(db,'progres',uid)).then(x=>x.exists()?x.data():null),
  save:(uid,d)=>setDoc(doc(db,'progres',uid),{...d,ts:serverTimestamp()}),
  watchAll:(cb,onErr)=>onSnapshot(collection(db,'progres'),s=>cb(s.docs.map(x=>({id:x.id,...x.data({serverTimestamps:'estimate'})}))),onErr)
};
