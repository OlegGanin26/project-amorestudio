const initialProducts=[
    {id:1,name:"Смартфон Nova X Pro 256 ГБ",category:"Смартфоны",price:72990,old:82990,emoji:"📱",bg:"#e9e6ff",rating:"4.9",reviews:128,stock:12},
    {id:2,name:"Ноутбук AirBook 14 • 16/512 ГБ",category:"Ноутбуки",price:84990,old:94990,emoji:"💻",bg:"#e2f1ff",rating:"4.8",reviews:86,stock:8},
    {id:3,name:"Наушники SoundBeat Wireless",category:"Наушники",price:8990,old:11990,emoji:"🎧",bg:"#ffe9dc",rating:"4.9",reviews:214,stock:25},
    {id:4,name:"Умные часы Pulse Watch 3",category:"Аксессуары",price:14990,old:17990,emoji:"⌚",bg:"#e1f7f1",rating:"4.7",reviews:74,stock:17},
    {id:5,name:"Смартфон Pixelite 9 128 ГБ",category:"Смартфоны",price:55990,old:59990,emoji:"📲",bg:"#fff0dc",rating:"4.8",reviews:92,stock:14},
    {id:6,name:"Игровая консоль GameBox S",category:"Аксессуары",price:42990,old:47990,emoji:"🎮",bg:"#eee7ff",rating:"4.9",reviews:163,stock:6},
{   id:7,name:"Планшет Tab M10 128 ГБ",category:"Аксессуары",price:24990,old:27990,emoji:"▣",bg:"#e5efff",rating:"4.6",reviews:58,stock:9},
    {id:8,name:"Портативная колонка Boom Mini",category:"Наушники",price:4990,old:5990,emoji:"🔊",bg:"#ffe7ee",rating:"4.7",reviews:119,stock:30}
];
const money=n=>new Intl.NumberFormat("ru-RU").format(n)+" ₽";
let products=JSON.parse(localStorage.getItem("em_products")||"null")||initialProducts;
let users=JSON.parse(localStorage.getItem("em_users")||"[]"), current=JSON.parse(localStorage.getItem("em_current")||"null");
let cart=JSON.parse(localStorage.getItem("em_cart")||"{}"), favorites=JSON.parse(localStorage.getItem("em_favs")||"[]"), orders=JSON.parse(localStorage.getItem("em_orders")||"[]");
let category="Все товары", authMode="login", accountTab="profile";

const $=s=>document.querySelector(s), $$=s=>[
    ...document.querySelectorAll(s)
];

const save=()=>{
    localStorage.setItem("em_products",JSON.stringify(products));
    localStorage.setItem("em_users",JSON.stringify(users));
    localStorage.setItem("em_current",JSON.stringify(current));
    localStorage.setItem("em_cart",JSON.stringify(cart));
    localStorage.setItem("em_favs",JSON.stringify(favorites));
    localStorage.setItem("em_orders",JSON.stringify(orders));
};

function toast(t){
    let el=$("#toast");
    el.textContent=t;
    el.classList.add("show");
    clearTimeout(toast.timer);
    toast.timer=setTimeout(()=>el.classList.remove("show"),2200)
}

function renderProducts(){
    let q=($("#search").value||$("#mobileSearch").value||"").toLowerCase();
    let list=products.filter(p=>(category==="Все товары"||p.category===category)&&p.name.toLowerCase().includes(q));
    let sort=$("#sort").value;if(sort==="low")list.sort((a,b)=>a.price-b.price);
    if(sort==="high")list.sort((a,b)=>b.price-a.price);
    $("#productGrid").innerHTML=list.length?list.map(p=>
        `<article class="product-card">
        <div class="product-visual" style="background:${p.bg}">
        <span class="emoji">
        ${p.emoji}</span>${p.old?`<span class="discount">-${Math.round((1-p.price/p.old)*100)}%</span>`:""}
        <button class="fav ${favorites.includes(p.id)?"on":""}" 
        data-fav="${p.id}" aria-label="В избранное">${favorites.includes(p.id)?"♥":"♡"}
        </button></div><div class="product-category">${p.category}</div><div class="product-name">
        ${p.name}</div><div class="rating">★ ${p.rating}
         <span>(${p.reviews} отзывов)</span></div><div class="price-row"><b class="price">${money(p.price)}
         </b>${p.old?`<span class="old-price">${money(p.old)}</span>`:""}
         <button class="add-btn" data-add="${p.id}" aria-label="Добавить в корзину">+</button></div></article>`)
         .join(""):'<p class="empty">Ничего не найдено. Попробуйте изменить запрос.</p>';$$("[data-add]")
         .forEach(b=>b.onclick=()=>addCart(+b.dataset.add));$$("[data-fav]").forEach(b=>b.onclick=()=>toggleFav(+b.dataset.fav))
}

function addCart(id){
    cart[id]=(cart[id]||0)+1;
    save();
    renderCart();
    toast("Товар добавлен в корзину")
}

function toggleFav(id){
    favorites=favorites.includes(id)?favorites.filter(x=>x!==id):[...favorites,id];
    save();
    renderProducts();
    toast(favorites.includes(id)?"Добавлено в избранное":"Удалено из избранного")
}

function countCart(){
    return Object.values(cart).reduce((a,b)=>a+b,0)
}

function renderCart(){
    let entries=Object.entries(cart).filter(([id,n])=>n>0);
    $("#cartCount").textContent=countCart();
    $("#mobileCartCount").textContent=countCart();
    $("#cartTitleCount").textContent=`(${countCart()})`;
    $("#cartItems").innerHTML=entries.length?entries.map(([id,n])=>{let p=products.find(x=>x.id===+id);
        if(!p)
            return "";
        return `<div class="cart-line"><div class="cart-thumb" style="background:${p.bg}">
        ${p.emoji}</div><div class="cart-line-info"><b>${p.name}</b><small>
        ${money(p.price)}</small></div><div class="qty"><button data-dec="${id}">
        −</button><b>${n}</b><button data-inc="${id}">+</button></div></div>`})
        .join(""):'<div class="empty">🛍️<br><br>Корзина пока пуста</div>';
        let total=entries.reduce((s,[id,n])=>s+(products.find(p=>p.id===+id)?.price||0)*n,0);
        $("#cartTotal").textContent=money(total);
        $$("[data-inc]").forEach(b=>b.onclick=()=>{cart[b.dataset.inc]++;
        save();
        renderCart()});$$("[data-dec]")
        .forEach(b=>b.onclick=()=>{let id=b.dataset.dec;cart[id]--;
        if(cart[id]<=0)
            delete cart[id];
        save();
        renderCart()})
}

function openCart(){
    renderCart();
    $("#overlay").classList.add("show");
    $("#cartDrawer").classList.add("open")
}

function closeAll(){
    $("#overlay").classList.remove("show");
    $("#cartDrawer").classList.remove("open");
    $$(".modal").forEach(m=>m.classList.remove("show"))
}

function openAuth(mode="login"){
    authMode=mode;
    $("#authModal").classList.add("show");
    $("#overlay").classList.add("show");
    setAuthMode(mode)
}

function setAuthMode(mode){
    authMode=mode;
    $$(".tab").forEach(t=>t.classList.toggle("active",t.dataset.auth===mode));
    $("#nameWrap").classList.toggle("hidden",mode!=="register");
    $("#authTitle").textContent=mode==="login"?"Рады видеть!":"Создадим аккаунт?";
    $("#authSubtitle").textContent=mode==="login"?"Войдите, чтобы продолжить покупки":"Регистрация займёт всего минуту";
    $("#authSubmit").textContent=mode==="login"?"Войти в аккаунт →":"Создать аккаунт →";
    $("#authMessage").textContent=""
}

function showAccount(){
    closeAll();
    $("#overlay").classList.add("show");
    $("#accountModal").classList.add("show");renderAccount()
}

function renderAccount(){
    if(!current){openAuth();
        return
    }
    let admin=current.role==="admin";
    $("#accountContent").innerHTML=`<div class="account-head"><div><h2>
    ${admin?"Панель администратора":"Личный кабинет"}</h2><p>${current.name} · 
    ${current.email}</p></div><button class="close" id="logout">↗</button></div><div class="account-layout"><div class="account-menu">
    ${(admin?["Товары","Заказы","Пользователи"]:["Профиль","Мои заказы","Избранное"])
    .map(t=>`<button data-tab="${t}" class="${accountTab===t?"active":""}">${t}</button>`)
    .join("")}</div><div class="account-panel" id="accountPanel"></div></div>`;
    $("#logout").onclick=()=>{current=null;save();closeAll();toast("Вы вышли из аккаунта")};
    $$("[data-tab]").forEach(b=>b.onclick=()=>{accountTab=b.dataset.tab;
        renderAccount()});
        renderPanel()
}

function renderPanel(){
    let panel=$("#accountPanel");
    if(!panel)return;
    let admin=current.role==="admin";
    if(admin&&accountTab==="Товары")
        {panel.innerHTML=`<h3>Добавить товар</h3><form class="admin-form" 
            id="productForm">
            <input name="name" placeholder="Название товара" required>
            <select name="category">
            <option>Смартфоны</option>
            <option>Ноутбуки</option>
            <option>Наушники</option>
            <option>Аксессуары</option>
            </select><input name="price" type="number" placeholder="Цена, ₽" required>
            <input name="emoji" placeholder="Эмодзи товара" value="📦">
            <button class="primary-btn">
            Добавить товар +</button></form>
            <h3 style="margin-top:20px">Каталог (${products.length})</h3>
            <div class="admin-list">${products.map(p=>`<div class="admin-row">
            <span>${p.emoji} ${p.name} · ${money(p.price)}
            </span><button data-delete="${p.id}">Удалить</button></div>`).join("")}
            </div>`;$("#productForm").onsubmit=e=>{e.preventDefault();
            let d=new FormData(e.target);
            products.unshift({id:Date.now(),name:d.get("name"),category:d.get("category"),price:+d.get("price"),old:0,emoji:d.get("emoji")||"📦",bg:"#eeeaff",rating:"5.0",reviews:0,stock:1});
            save();
            renderProducts();
            renderPanel();
            toast("Товар добавлен")};
            $$("[data-delete]").forEach(b=>b.onclick=()=>{products=products.filter(p=>p.id!==+b.dataset.delete);
            delete cart[b.dataset.delete];
            save();
            renderProducts();
            renderPanel()
        })
    }
    else if(admin&&accountTab==="Заказы")
        {panel.innerHTML=`<h3>Заказы (${orders.length})</h3>${orders.length?orders.map(o=>`<div class="admin-row"><span>#${o.id} · ${o.email}<br><small>${o.items} товара · ${money(o.total)} · ${o.status}</small></span><button data-status="${o.id}">Выполнен</button></div>`)
        .join(""):'<p class="muted">Заказов пока нет.</p>'} `;
        $$("[data-status]").forEach(b=>b.onclick=()=>{let o=orders.find(x=>x.id===+b.dataset.status);
        o.status="Выполнен";
        save();
        renderPanel()
    })
}
    else if(admin&&accountTab==="Пользователи")
        {panel.innerHTML=`<h3>Пользователи (${users.length})</h3>${users.map(u=>`<div class="admin-row">
        <span>${u.name}<br><small>${u.email}</small></span><span>${u.role}</span></div>`).join("")}`
    }
    else if(accountTab==="Мои заказы"){
        let mine=orders.filter(o=>o.email===current.email);
        panel.innerHTML=`<h3>История заказов</h3>
        ${mine.length?mine.map(o=>`<div class="admin-row"><span>Заказ #${o.id}<br><small>
        ${o.items} товара · ${o.status}</small></span><b>${money(o.total)}</b></div>`)
        .join(""):'<p class="muted">У вас пока нет заказов.</p>'}`
    }
    else if(accountTab==="Избранное"){
        let fav=products.filter(p=>favorites.includes(p.id));
        panel.innerHTML=`<h3>Избранное</h3>${fav.length?fav.map(p=>`<div class="admin-row"><span>
            ${p.emoji} ${p.name}</span><b>${money(p.price)}</b></div>`).join(""):'<p class="muted">Список избранного пуст.</p>'}`
    }
    else{
        panel.innerHTML=`<h3>Ваш профиль</h3><p><b>Имя:</b> ${current.name}</p><p><b>Email:</b>
         ${current.email}</p><p class="muted">Спасибо, что выбираете ElectroMarket!</p>`
        }
}

$("#authForm").onsubmit=e=>{
    e.preventDefault();
    let email=$("#authEmail").value.trim().toLowerCase(),password=$("#authPassword").value,name=$("#authName").value.trim();
    if(email==="admin@electromarket.ru"&&password==="admin123"){
        current={name:"Администратор",email,role:"admin"};
        accountTab="Товары";
        save();
        closeAll();
        showAccount();
        return
    }
    if(authMode==="register"){
        if(users.some(u=>u.email===email)){
             $("#authMessage").textContent="Этот email уже зарегистрирован.";
             return
            }
            current={name:name||"Покупатель",email,role:"user",password};
            users.push(current);
            delete current.password;
            toast("Аккаунт создан!")
        }
        else{
            let u=users.find(u=>u.email===email&&u.password===password);
            if(!u){$("#authMessage").textContent="Неверный email или пароль.";
                return
            }
            current={name:u.name,email:u.email,role:"user"};
            accountTab="Профиль"
        }
        save();
        closeAll();
        showAccount()
};

$("#checkout").onclick=()=>{
    if(!countCart()){
        toast("Корзина пуста");
        return
    }
    if(!current){
        closeAll();
        openAuth();
        toast("Войдите, чтобы оформить заказ");
        return
    }
    let entries=Object.entries(cart),total=entries.reduce((s,[id,n])=>s+(products.find(p=>p.id===+id)?.price||0)*n,0);
    orders.unshift({id:Date.now(),email:current.email,items:countCart(),total,status:"Принят"});
    cart={};
    save();
    renderCart();
    closeAll();
    toast("Заказ оформлен! Спасибо за покупку.")
};

$("#accountBtn").onclick=()=>current?showAccount():openAuth();

$("#mobileAccount").onclick=()=>current?showAccount():openAuth();

$("#cartOpen").onclick=openCart;

$("#mobileCart").onclick=openCart;

$("#overlay").onclick=closeAll;

$$("[data-close]").forEach(b=>b.onclick=closeAll);

$$(".tab").forEach(b=>b.onclick=()=>setAuthMode(b.dataset.auth));

$$(".category").forEach(b=>b.onclick=()=>{$$(".category").forEach(x=>x.classList.remove("active"));
    b.classList.add("active");
    category=b.dataset.category;
    renderProducts()}
);

$("#sort").onchange=renderProducts;

$("#search").oninput=()=>{ $("#mobileSearch").value=$("#search").value;
    renderProducts()
};

$("#mobileSearch").oninput=()=>{ $("#search").value=$("#mobileSearch").value;
    renderProducts()
};

renderProducts();

renderCart();