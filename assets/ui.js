// 全ページ共通: スクロール表示、目次の現在位置、コピー、トップへ戻る
(() => {
  // スクロールで表示（JSが動かない環境では最初から表示される）
  const items = document.querySelectorAll(".card, main section");
  if ("IntersectionObserver" in window) {
    const io = new IntersectionObserver((entries) => {
      let i = 0;
      entries.forEach((e) => {
        if (!e.isIntersecting) return;
        e.target.style.setProperty("--delay", `${i++ * 70}ms`);
        e.target.classList.add("in");
        io.unobserve(e.target);
      });
    });
    items.forEach((el) => { el.classList.add("reveal"); io.observe(el); });
  }

  // タブ切り替え時のアニメーション
  document.querySelectorAll(".tab-btn").forEach((btn) =>
    btn.addEventListener("click", () => {
      document.querySelectorAll(".card").forEach((card) => {
        card.classList.remove("reveal", "in", "pop");
        void card.offsetWidth; // アニメーションを最初からやり直す
        card.classList.add("pop");
      });
    })
  );

  // 表をスマホで縦積みにするための見出し
  document.querySelectorAll(".table-wrap table").forEach((table) => {
    const heads = [...table.querySelectorAll("thead th")].map((th) => th.textContent.trim());
    if (!heads.length) return;
    table.classList.add("stack");
    table.querySelectorAll("tbody tr").forEach((tr) =>
      [...tr.cells].forEach((td, i) => (td.dataset.label = heads[i] || ""))
    );
  });

  // コピーボタン
  document.querySelectorAll(".copy-btn").forEach((btn) => {
    const label = btn.textContent;
    let timer;
    btn.addEventListener("click", async () => {
      const code = btn.previousElementSibling; // 直前の <pre>
      try {
        await navigator.clipboard.writeText(code.textContent.trim());
        btn.textContent = "コピーしました ✓";
        btn.classList.add("done");
      } catch {
        getSelection().selectAllChildren(code);
        btn.textContent = "選択しました。長押しでコピーしてください";
      }
      clearTimeout(timer);
      timer = setTimeout(() => {
        btn.textContent = label;
        btn.classList.remove("done");
      }, 2000);
    });
  });

  // 目次とトップへ戻るボタン
  const toc = document.querySelector("nav.toc");
  const links = toc ? [...toc.querySelectorAll('a[href^="#"]')] : [];
  const top = document.createElement("button");
  top.type = "button";
  top.className = "to-top";
  top.textContent = "↑";
  top.setAttribute("aria-label", "ページの先頭へ戻る");
  top.addEventListener("click", () => window.scrollTo({ top: 0 }));
  document.body.append(top);

  let current;
  const update = () => {
    top.classList.toggle("show", scrollY > 500);
    if (!links.length) return;
    let active = links[0];
    for (const a of links) {
      const sec = document.getElementById(a.hash.slice(1));
      if (sec && sec.getBoundingClientRect().top <= 120) active = a;
    }
    if (innerHeight + scrollY >= document.body.scrollHeight - 4) active = links.at(-1);
    if (active === current) return;
    current?.classList.remove("current");
    active.classList.add("current");
    current = active;
    // 横スクロール目次で現在の項目を中央に寄せる（ページ自体は動かさない）
    toc.scrollTo({
      left: toc.scrollLeft + active.getBoundingClientRect().left - toc.getBoundingClientRect().left
        - (toc.clientWidth - active.offsetWidth) / 2,
      behavior: "smooth",
    });
  };
  addEventListener("scroll", update, { passive: true });
  update();
})();
