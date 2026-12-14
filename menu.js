// Боковое меню: добавляет кнопку «Меню» и ссылку «Оптовикам» в шапку и выезжающую слева панель.
(function(){
  var src=document.currentScript.getAttribute("src"),B=src.replace(/menu\.js.*$/,"");
  var SEC=[
    ["Интерьер и отделка",0,2700,["Клеи","Сухие смеси","Шпатлёвки","Краски","Грунтовки","Лаки","Герметики","Монтажная пена","Обои"]],
    ["Инструменты",1,610,["Кисти и валики","Герметики","Монтажная пена"]],
    ["Стройматериалы",2,444,["Сухие смеси","Клеи","Краски"]],
    ["Крепёж",3,301,[]],
    ["Всё для дома и сада",4,93,[]],
    ["Инженерные системы",5,68,[]]
  ];
  var LINKS=[["Калькулятор расхода","calc.html"],["Оплата и доставка","info.html#delivery"],["О компании","info.html#about"],["Контакты","info.html#contacts"],["Политика конфиденциальности","privacy.html"]];
  function esc(s){return s.replace(/&/g,"&amp;").replace(/</g,"&lt;")}
  var h='<div class="mhead"><b>Разделы</b><button class="x" data-m="close" aria-label="Закрыть меню">×</button></div><div class="mbody">'
   +'<a class="mtop" href="'+B+'wholesale.html">Оптовикам</a>'
   +SEC.map(function(s,i){
      var u=B+"index.html#cat="+s[1];
      return '<div class="msec"><button class="mrow" data-m="tog" data-i="'+i+'" aria-expanded="false"><span>'+esc(s[0])+'</span><small>'+s[2]+'</small><i aria-hidden="true">›</i></button>'
       +'<div class="msub" hidden><a href="'+u+'">Все товары раздела</a>'+s[3].map(function(k){return '<a href="'+u+'&k='+encodeURIComponent(k)+'">'+esc(k)+'</a>'}).join("")+'</div></div>'}).join("")
   +'<div class="mlinks">'+LINKS.map(function(l){return '<a href="'+B+l[1]+'">'+l[0]+'</a>'}).join("")+'</div></div>';
  var ov=document.createElement("div");ov.className="mov";ov.id="mov";
  var pn=document.createElement("aside");pn.className="mpanel";pn.id="mpanel";pn.setAttribute("aria-label","Меню");pn.innerHTML=h;
  document.body.appendChild(ov);document.body.appendChild(pn);
  var bar=document.querySelector("header .bar");
  if(bar){
    var b=document.createElement("button");b.className="menub";b.id="menub";b.setAttribute("aria-label","Открыть меню");b.setAttribute("aria-expanded","false");b.innerHTML='<svg width="20" height="20" viewBox="0 0 20 20" aria-hidden="true"><path d="M2 5h16M2 10h16M2 15h16" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg><span>Меню</span>';
    bar.insertBefore(b,bar.firstChild);
    var tel=bar.querySelector(".tcol")||bar.querySelector(".tel");
    var w=document.createElement("a");w.className="wh";w.href=B+"wholesale.html";w.textContent="Оптовикам";
    bar.insertBefore(w,tel);
    b.addEventListener("click",open);
  }
  function open(){pn.classList.add("open");ov.classList.add("open");var b=document.getElementById("menub");if(b)b.setAttribute("aria-expanded","true");document.body.style.overflow="hidden"}
  function close(){pn.classList.remove("open");ov.classList.remove("open");var b=document.getElementById("menub");if(b)b.setAttribute("aria-expanded","false");document.body.style.overflow=""}
  ov.addEventListener("click",close);
  pn.addEventListener("click",function(e){
    var t=e.target.closest("[data-m]");
    if(t){var a=t.dataset.m;if(a==="close")close();else if(a==="tog"){var sub=t.parentNode.querySelector(".msub"),on=sub.hidden;sub.hidden=!on;t.setAttribute("aria-expanded",on?"true":"false");t.classList.toggle("on",on)}return}
    if(e.target.closest("a"))close();
  });
  document.addEventListener("keydown",function(e){if(e.key==="Escape")close()});
  if(document.documentElement.classList.contains("v2")){var f=document.querySelector("footer .wrap");if(f)f.insertAdjacentHTML("beforeend",'<small class="credit">Фон: фото Benh Lieu Song, лицензия <a href="https://creativecommons.org/licenses/by-sa/4.0/" target="_blank" rel="noopener">CC BY-SA 4.0</a>, <a href="https://commons.wikimedia.org/wiki/File:Hong_Kong_Harbour_Night_2019-06-11.jpg" target="_blank" rel="noopener">Wikimedia Commons</a></small>')}
})();
