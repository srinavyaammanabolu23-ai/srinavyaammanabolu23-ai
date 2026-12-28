import { firebaseConfig } from './auth-config.js';

export function connectAccountControls({ sdk, app, doc = document }) {
  const get = id => doc.getElementById(id);
  const panel = get('accountPanel'), login = get('accountSignIn'),
    logout = get('accountSignOut'), status = get('accountStatus'),
    account = get('accountIdentity'), email = get('accountEmail');
  const auth = sdk.getAuth(app);
  let previousUid = null;
  let busy = false;
  let user = null;
  const message = (text, error=false) => {
    status.textContent = text;
    status.classList.toggle('error', error);
  };
  function refreshControls(){
    login.hidden = !!user;
    logout.hidden = !user;
    login.disabled = busy;
    logout.disabled = busy;
  }
  const ready = sdk.setPersistence(auth, sdk.browserLocalPersistence).catch(() => {
    // Fall back to the browser SDK's default instead of fabricating a session.
    message('Your browser may not remember your sign-in after closing this tab.', true);
  });
  const unsubscribe = sdk.onAuthStateChanged(auth, next => {
    const switched = previousUid !== null && previousUid !== (next?.uid ?? null);
    if(switched) get('demo').click(); // clear custom CSV on sign-out or account switch
    previousUid = next?.uid ?? null;
    user = next;
    account.textContent = next ? (next.displayName || 'Signed-in user') : 'Guest workspace';
    email.textContent = next?.email || (next ? 'Google account' : 'No account needed to explore');
    refreshControls();
  }, () => {
    user = null;
    account.textContent='Guest workspace';
    email.textContent='No account needed to explore';
    refreshControls();
    message('Account service is temporarily unavailable. You can continue as a guest.', true);
  });
  login.addEventListener('click', async () => {
    if(busy) return;
    busy=true;refreshControls();message('Opening Google sign-in…');
    try{
      await ready;
      await sdk.signInWithPopup(auth, new sdk.GoogleAuthProvider());
      message('Signed in. Your sales data remains in this browser.');
    }catch(e){
      const messages={
        'auth/popup-closed-by-user':'Sign-in was cancelled. You can continue as a guest.',
        'auth/popup-blocked':'Allow pop-ups for this site, then try again.',
        'auth/unauthorized-domain':'Sign-in is not configured for this domain. Continue as a guest.',
        'auth/network-request-failed':'Network error. You can continue as a guest.'
      };
      message(messages[e?.code] || 'Sign-in could not finish. Try again or continue as a guest.',true);
    }finally{busy=false;refreshControls()}
  });
  logout.addEventListener('click', async () => {
    if(busy) return;
    busy=true;refreshControls();message('Signing out…');
    try{await sdk.signOut(auth);message('Signed out. Your uploaded data has been cleared from this view.');}
    catch{message('Sign-out could not finish. Please try again.',true)}
    finally{busy=false;refreshControls()}
  });
  panel.hidden = false;
  return {auth,unsubscribe};
}
async function init(){
  // Unconfigured production continues to work as a guest; never simulate auth.
  if(!firebaseConfig?.apiKey || !firebaseConfig?.authDomain || !firebaseConfig?.projectId || !firebaseConfig?.appId)return;
  const panel=document.getElementById('accountPanel');
  try{
    const [appSdk,authSdk]=await Promise.all([
      import('https://www.gstatic.com/firebasejs/13.5.1/firebase-app.js'),
      import('https://www.gstatic.com/firebasejs/13.5.1/firebase-auth.js')
    ]);
    connectAccountControls({sdk:authSdk, app:appSdk.initializeApp(firebaseConfig)});
  }catch{
    // Guest dashboard and CSV functions are independent from account service.
    panel.hidden=false;
    document.getElementById('accountSignIn').hidden=true;
    document.getElementById('accountSignOut').hidden=true;
    document.getElementById('accountStatus').textContent='Account service unavailable. All guest features remain available.';
  }
}
if(typeof document!=='undefined')init();
