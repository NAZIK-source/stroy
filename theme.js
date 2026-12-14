// Переключатель оформления для просмотра: ?v=2 включает серый тёмный вариант, ?v=1 основной.
// Выбор помнится только в текущей вкладке (sessionStorage): в новой вкладке всегда открывается вариант 1.
try{var q=new URLSearchParams(location.search).get("v");if(q==="2")sessionStorage.setItem("sp_v","2");if(q==="1")sessionStorage.removeItem("sp_v");try{localStorage.removeItem("sp_v")}catch(e){}if(sessionStorage.getItem("sp_v")==="2")document.documentElement.classList.add("v2")}catch(e){}
