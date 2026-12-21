/* ============================================================
   FRONTEND YAMASI  (index.html içindeki <script> bölümünde)
   ------------------------------------------------------------
   1) `const DB = { ... sentetik veriler ... };` bloğunu şununla değiştir:
   ============================================================ */
const DB = {
  kullanicilar: [], kategoriler: [], sikayetler: [],
  sikayet_loglari: [], rotalar: [], rota_duraklari: []
};

/* 2) Eski ApiService nesnesini şununla değiştir: */
const ApiService = {
  // PHP ağ geçidi üzerinden:   "/php/api/index.php"
  // Doğrudan FastAPI'ye:       "http://localhost:8000/api"
  BASE_URL: "/php/api/index.php",

  async request(method, path, body) {
    let res;
    try {
      res = await fetch(this.BASE_URL + path, {
        method,
        headers: { "Content-Type": "application/json", "X-User-Id": String(activeUserId) },
        body: body ? JSON.stringify(body) : undefined
      });
    } catch (err) {
      throw new Error("Sunucuya bağlanılamadı.");
    }
    const data = await res.json().catch(() => null);
    if (!res.ok) {
      const d = data && data.detail;
      throw new Error(typeof d === "string" ? d : "Geçersiz veya eksik bilgi girdiniz.");
    }
    return data;
  }
};

async function loadData() {
  const data = await ApiService.request("GET", "/bootstrap");
  Object.assign(DB, data);
  DB.sikayet_loglari.forEach((l) => { if (l.eski_durum == null) l.eski_durum = "-"; });
}

/* 3) DOMContentLoaded dinleyicisini şununla değiştir: */
window.addEventListener("DOMContentLoaded", async () => {
  try {
    await loadData();
  } catch (e) {
    alert(e.message);
    return;
  }
  initUserSelect();
  initFormSelects();
  initMaps();
  refreshAllViews();
  document.getElementById("routeDate").value = new Date().toISOString().slice(0, 10);
});

/* 4) Aşağıdaki 4 fonksiyonu aynı isimli eskileriyle değiştir.
      (checkDuplicateLive canlı uyarı için olduğu gibi kalabilir; sunucu zaten
       kayıt anında tekrar kontrolünü kendisi yeniden yapar.) */

async function handleCreateComplaint(e) {
  e.preventDefault();
  try {
    await ApiService.request("POST", "/sikayetler", {
      kategori_id: Number(document.getElementById("formKategori").value),
      ilce: document.getElementById("formIlce").value.trim(),
      mahalle: document.getElementById("formMahalle").value.trim(),
      adres_metni: document.getElementById("formAdres").value.trim(),
      enlem: parseFloat(document.getElementById("formEnlem").value),
      boylam: parseFloat(document.getElementById("formBoylam").value)
    });
    await loadData();
    refreshAllViews();
    switchTab("sikayetler");
  } catch (err) { alert(err.message); }
}

async function handleLinkDuplicate() {
  if (!detectedMatch) return;
  const id = detectedMatch.complaint.id;
  try {
    const updated = await ApiService.request("POST", `/sikayetler/${id}/tekrar`);
    alert(`#${updated.id} nolu kaydın tekrar sayısı artırıldı (${updated.tekrar_sayisi}). Gereksiz saha çıkışı önlendi.`);
    await loadData();
    refreshAllViews();
    switchTab("sikayetler");
  } catch (err) { alert(err.message); }
}

async function handleUpdateStatus(e) {
  e.preventDefault();
  const id = Number(document.getElementById("modalComplaintId").value);
  try {
    await ApiService.request("PATCH", `/sikayetler/${id}/durum`, {
      durum: document.getElementById("modalNewStatus").value,
      not_metni: document.getElementById("modalNote").value.trim()
    });
    await loadData();
    refreshAllViews();
    openComplaintModal(id);
  } catch (err) { alert(err.message); }
}

async function handleCreateRoute(e) {
  e.preventDefault();
  const checked = [...document.querySelectorAll('input[name="routeStopCheck"]:checked')].map((el) => Number(el.value));
  if (!checked.length) { alert("En az 1 adet şikayet seçmelisiniz."); return; }
  try {
    await ApiService.request("POST", "/rotalar", {
      baslik: document.getElementById("routeTitle").value.trim(),
      atanan_kullanici_id: Number(document.getElementById("routeOfficerSelect").value),
      vardiya_tarihi: document.getElementById("routeDate").value,
      sikayet_idleri: checked
    });
    document.getElementById("routeTitle").value = "";
    await loadData();
    refreshAllViews();
  } catch (err) { alert(err.message); }
}
