(function(){
  // Every visit opens in dark mode. A light/dark choice made with the toggle
  // only lasts for the current browser tab session (sessionStorage).
  var t='dark';
  try{
    localStorage.removeItem('bitfari-theme'); // clear the old, permanent preference
    t=sessionStorage.getItem('bitfari-theme')||'dark';
  }catch(e){}
  document.documentElement.setAttribute('data-theme',t==='light'?'light':'dark');
})();
