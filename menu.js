// Боковое меню: добавляет кнопку «Меню» и ссылку «Оптовикам» в шапку и выезжающую слева панель.
(function(){
  var src=document.currentScript.getAttribute("src"),B=src.replace(/menu\.js.*$/,""),L=document.documentElement.getAttribute("data-var")==="2"?B+"v2/":B;
  var CF=["catalog-interer.html","catalog-instrumenty.html","catalog-stroymaterialy.html","catalog-krepezh.html","catalog-dom-i-sad.html","catalog-inzhenernye.html"];
  var SEC=[
    ["Интерьер и отделка",0,2700,["Клеи","Сухие смеси","Шпатлёвки","Краски","Грунтовки","Лаки","Герметики","Монтажная пена","Обои"]],
    ["Инструменты",1,610,["Кисти и валики","Герметики","Монтажная пена"]],
    ["Стройматериалы",2,444,["Сухие смеси","Клеи","Краски"]],
    ["Крепёж",3,301,[]],
    ["Всё для дома и сада",4,93,[]],
    ["Инженерные системы",5,68,[]]
  ];
  var LINKS=[["Весь каталог","catalog.html"],["Избранное","favorites.html"],["Сравнение товаров","compare.html"],["Подборки товаров","podbor/"],["Полезные статьи","stati/"],["Написать в Telegram","https://t.me/stroyprice_kz_bot"],["Оставить заявку","index.html#request"],["Калькулятор расхода","calc.html"],["Оплата и доставка","info.html#delivery"],["О компании","info.html#about"],["Контакты","info.html#contacts"],["Политика конфиденциальности","privacy.html"]];
  function esc(s){return s.replace(/&/g,"&amp;").replace(/</g,"&lt;")}
  var h='<div class="mhead"><b>Разделы</b><button class="x" data-m="close" aria-label="Закрыть меню">×</button></div><div class="mbody">'
   +'<a class="mtop" href="'+L+'wholesale.html">Оптовикам</a>'
   +SEC.map(function(s,i){
      var u=L+CF[s[1]];
      return '<div class="msec"><button class="mrow" data-m="tog" data-i="'+i+'" aria-expanded="false"><span>'+esc(s[0])+'</span><small>'+s[2]+'</small><i aria-hidden="true">›</i></button>'
       +'<div class="msub" hidden><a href="'+u+'">Все товары раздела</a>'+s[3].map(function(k){return '<a href="'+u+'#k='+encodeURIComponent(k)+'">'+esc(k)+'</a>'}).join("")+'</div></div>'}).join("")
   
   +'<div class="mlinks">'+LINKS.map(function(l){return '<a href="'+(/^https?:/.test(l[1])?l[1]+'" target="_blank" rel="noopener':L+l[1])+'">'+l[0]+'</a>'}).join("")+'</div></div>';
  var ov=document.createElement("div");ov.className="mov";ov.id="mov";
  var pn=document.createElement("aside");pn.className="mpanel";pn.id="mpanel";pn.setAttribute("aria-label","Меню");pn.innerHTML=h;
  document.body.appendChild(ov);document.body.appendChild(pn);
  var bar=document.querySelector("header .bar");
  if(bar){
    var b=document.createElement("button");b.className="menub";b.id="menub";b.setAttribute("aria-label","Открыть меню");b.setAttribute("aria-expanded","false");b.innerHTML='<svg width="20" height="20" viewBox="0 0 20 20" aria-hidden="true"><path d="M2 5h16M2 10h16M2 15h16" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg><span>Меню</span>';
    bar.insertBefore(b,bar.firstChild);
    var tel=bar.querySelector(".tcol")||bar.querySelector(".tel");
    var w=document.createElement("a");w.className="wh";w.href=L+"wholesale.html";w.textContent="Оптовикам";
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
  // Избранное и сравнение (хранятся в браузере)
  var FAV="sp_fav",CMP="sp_cmp",MAXC=4;
  function lsGet(k){try{var a=JSON.parse(localStorage.getItem(k)||"[]");return Array.isArray(a)?a:[]}catch(e){return[]}}
  function lsSet(k,a){try{localStorage.setItem(k,JSON.stringify(a))}catch(e){}}
  var tmsg=document.createElement("div");tmsg.className="toast";tmsg.id="toast2";document.body.appendChild(tmsg);
  function say(t){tmsg.textContent=t;tmsg.className="toast on";clearTimeout(say.t);say.t=setTimeout(function(){tmsg.className="toast"},1800)}
  function refreshFav(){var f=lsGet(FAV),c=lsGet(CMP);
    [].forEach.call(document.querySelectorAll("[data-fav]"),function(b){var on=f.indexOf(+b.dataset.fav)>-1;b.classList.toggle("on",on);if(b.classList.contains("heart"))b.textContent=on?"\u2665":"\u2661"});
    [].forEach.call(document.querySelectorAll("[data-cmp]"),function(b){b.classList.toggle("on",c.indexOf(+b.dataset.cmp)>-1)});
    var fc=document.getElementById("favc"),cc=document.getElementById("cmpc");if(fc)fc.textContent=f.length;if(cc)cc.textContent=c.length}
  function toggleList(key,id,max){var a=lsGet(key),i=a.indexOf(id);if(i>-1){a.splice(i,1)}else{if(max&&a.length>=max){say("Сравнить можно не больше "+max+" товаров");return}a.push(id);say(key===FAV?"Добавлено в избранное":"Добавлено к сравнению")}lsSet(key,a);refreshFav();document.dispatchEvent(new Event("spchange"))}
  document.addEventListener("click",function(e){var f=e.target.closest("[data-fav]"),c=e.target.closest("[data-cmp]");if(f){e.preventDefault();toggleList(FAV,+f.dataset.fav)}else if(c){e.preventDefault();toggleList(CMP,+c.dataset.cmp,MAXC)}});
  if(bar){var cart2=bar.querySelector(".cartb");var ib=document.createElement("span");ib.className="iconbs";ib.innerHTML='<a class="iconb" href="'+L+'favorites.html" title="Избранное" aria-label="Избранное">\u2661<i id="favc">0</i></a><a class="iconb" href="'+L+'compare.html" title="Сравнение" aria-label="Сравнение">\u21C4<i id="cmpc">0</i></a>';bar.insertBefore(ib,cart2)}
  refreshFav();
  var mo=new MutationObserver(function(){clearTimeout(mo.t);mo.t=setTimeout(refreshFav,60)});mo.observe(document.body,{childList:true,subtree:true});
  // «Заказать звонок»
  var cb=document.createElement("div");cb.className="cbov";cb.id="cbov";cb.hidden=true;
  cb.innerHTML='<div class="cbox" role="dialog" aria-modal="true" aria-labelledby="cbt"><button class="x" id="cbx" aria-label="Закрыть">×</button><h3 id="cbt">Заказать звонок</h3><p class="meta">Оставьте номер, и менеджер перезвонит вам.</p><form id="cbf"><input id="cbn" required maxlength="80" placeholder="Ваше имя" autocomplete="name"><input id="cbp" required type="tel" maxlength="30" placeholder="Телефон" autocomplete="tel"><input id="cbw" name="website" tabindex="-1" autocomplete="off" style="position:absolute;left:-9999px" aria-hidden="true"><label class="agree"><input id="cba" type="checkbox" required> Согласен на обработку персональных данных (<a href="'+L+'privacy.html" target="_blank">политика</a>)</label><button class="btn" type="submit">Жду звонка</button></form><div id="cbr" class="meta"></div></div>';
  document.body.appendChild(cb);
  function cbOpen(){cb.hidden=false;document.body.style.overflow="hidden";setTimeout(function(){document.getElementById("cbn").focus()},50)}
  function cbClose(){cb.hidden=true;document.body.style.overflow=""}
  if(bar){
    var cbtn=document.createElement("button");cbtn.className="callb";cbtn.type="button";cbtn.textContent="Заказать звонок";
    var cart=bar.querySelector(".cartb");bar.insertBefore(cbtn,cart);cbtn.addEventListener("click",cbOpen);
  }
  document.getElementById("cbx").addEventListener("click",cbClose);
  cb.addEventListener("click",function(e){if(e.target===cb)cbClose()});
  document.addEventListener("keydown",function(e){if(e.key==="Escape"&&!cb.hidden)cbClose()});
  document.getElementById("cbf").addEventListener("submit",function(e){e.preventDefault();
    var n=document.getElementById("cbn").value.trim(),p=document.getElementById("cbp").value.trim(),r=document.getElementById("cbr");
    var wa="Прошу перезвонить (заявка с сайта StroyPrice)\nИмя: "+n+"\nТелефон: "+p;
    var b=e.target.querySelector("button[type=submit]");b.disabled=true;b.textContent="Отправляем…";
    fetch(B+"send.php",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({type:"request",name:n,phone:p,comment:"Просьба перезвонить",website:document.getElementById("cbw").value})}).then(function(x){return x.json()}).then(function(j){return!!(j&&j.ok)}).catch(function(){return false}).then(function(ok){
      b.disabled=false;b.textContent="Жду звонка";
      r.innerHTML=ok?"<b>Заявка отправлена.</b> Мы перезвоним вам.":'<b>Не удалось отправить на почту.</b> Отправьте заявку в WhatsApp: <a class="btn" style="display:inline-block;width:auto;padding:8px 18px" target="_blank" rel="noopener" href="https://wa.me/77717210090?text='+encodeURIComponent(wa)+'">Открыть WhatsApp</a>';
      if(ok)e.target.reset()});
  });
  var tg=document.createElement("a");tg.className="tgfab";tg.href="https://t.me/stroyprice_kz_bot";tg.target="_blank";tg.rel="noopener";tg.setAttribute("aria-label","Написать в Telegram");tg.innerHTML='<svg width="28" height="28" viewBox="0 0 24 24" aria-hidden="true"><path fill="#fff" d="M9.8 15.6l-.4 4.1c.6 0 .9-.3 1.200-.6l2.900-2.800 6 4.400c1.100.6 1.900.3 2.200-1l3.900-18.300c.4-1.600-.6-2.300-1.700-1.900L1.100 9.300c-1.500.6-1.500 1.500-.3 1.900l5.900 1.800L20.400 4.400c.6-.4 1.200-.2.700.2z"/></svg>';document.body.appendChild(tg);
  var st=document.querySelector(".sticky");if(st)st.insertAdjacentHTML("beforeend",'<a href="https://t.me/stroyprice_kz_bot" target="_blank" rel="noopener">Telegram</a>');
  var fl=document.querySelector("footer .foot div:last-child");if(fl)fl.insertAdjacentHTML("beforeend",'<a href="https://t.me/stroyprice_kz_bot" target="_blank" rel="noopener">Telegram</a>');
  var fab=document.createElement("a");fab.className="wafab";fab.href="https://wa.me/77717210090";fab.target="_blank";fab.rel="noopener";fab.setAttribute("aria-label","Написать в WhatsApp");fab.innerHTML='<svg width="30" height="30" viewBox="0 0 32 32" aria-hidden="true"><path fill="#fff" d="M16 3C9 3 3.4 8.6 3.4 15.5c0 2.3.6 4.4 1.7 6.3L3 29l7.4-2c1.8 1 3.800 1.500 5.600 1.500 6.900 0 12.600-5.600 12.600-12.500S22.900 3 16 3zm6.500 17.800c-.3.800-1.600 1.500-2.200 1.600-.6.100-1.300.100-2.100-.1-.5-.2-1.100-.4-1.900-.8-3.300-1.400-5.400-4.700-5.600-4.900-.2-.2-1.300-1.700-1.300-3.200s.8-2.300 1.100-2.600c.3-.3.600-.4.800-.4h.6c.2 0 .5-.1.700.5.300.600.900 2.100 1 2.300.1.100.1.300 0 .5-.1.200-.2.300-.3.500l-.5.600c-.2.200-.3.300-.1.700.2.300.8 1.300 1.700 2.100 1.200 1 2.100 1.300 2.500 1.500.3.100.5.100.7-.1.200-.3.800-.9 1-1.200.2-.3.400-.2.700-.1.300.1 1.700.8 2 1 .3.100.5.200.6.300.1.200.1.800-.2 1.600z"/></svg>';document.body.appendChild(fab);
  document.addEventListener("keydown",function(e){if(e.key==="Escape")close()});
  if(document.documentElement.classList.contains("v2")){var f=document.querySelector("footer .wrap");if(f)f.insertAdjacentHTML("beforeend",'<small class="credit">Фон: фото Benh Lieu Song, лицензия <a href="https://creativecommons.org/licenses/by-sa/4.0/" target="_blank" rel="noopener">CC BY-SA 4.0</a>, <a href="https://commons.wikimedia.org/wiki/File:Hong_Kong_Harbour_Night_2019-06-11.jpg" target="_blank" rel="noopener">Wikimedia Commons</a></small>')}
})();
