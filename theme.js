// Переключатель оформления для просмотра: ?v=2 включает серый вариант, ?v=1 возвращает основной.
try{var q=new URLSearchParams(location.search).get("v");if(q==="2")localStorage.setItem("sp_v","2");if(q==="1")localStorage.removeItem("sp_v");if(localStorage.getItem("sp_v")==="2")document.documentElement.classList.add("v2")}catch(e){}
