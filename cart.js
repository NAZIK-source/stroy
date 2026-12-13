// Корзина на страницах товаров: общая с каталогом (localStorage, ключ sp_cart)
(function(){
  var cart={};try{cart=JSON.parse(localStorage.getItem("sp_cart")||"{}")}catch(e){}
  var cc=document.getElementById("cc");
  function upd(){var n=0;for(var k in cart)n+=cart[k];if(cc)cc.textContent=n}
  upd();
  var b=document.getElementById("add");
  if(b)b.addEventListener("click",function(){
    var i=b.dataset.i;cart[i]=(cart[i]||0)+1;
    try{localStorage.setItem("sp_cart",JSON.stringify(cart))}catch(e){}
    upd();b.textContent="Добавлено ✓";b.classList.add("ok");
    setTimeout(function(){b.textContent="В корзину";b.classList.remove("ok")},1200);
    var t=document.getElementById("toast");if(t){t.textContent="Товар добавлен в корзину";t.className="toast on";setTimeout(function(){t.className="toast"},1800)}
  });
})();
