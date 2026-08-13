/** Runs before paint so the first frame matches the stored theme. */
export const THEME_BOOTSTRAP = `(function(){try{var p=localStorage.getItem("duo-theme")||"system";var dark=p==="dark"||(p!=="light"&&window.matchMedia("(prefers-color-scheme: dark)").matches);document.documentElement.setAttribute("data-theme",dark?"dark":"light");}catch(e){}})();`;
