// RightBerry 全ページ共通: スクロール表示、目次の現在位置、コピー、トップへ戻る、
// トップページのカテゴリ絞り込み＋検索。
// JSが無効・読み込みが遅い場合でも本文が最初から表示されるよう、
// 非表示化（.reveal）はJSが動いたときだけ付ける。
(() => {
  const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)").matches;

  // --- スクロールで表示 ---
  const items = document.querySelectorAll(".card, main section");
  if ("IntersectionObserver" in window && !reducedMotion) {
    const io = new IntersectionObserver(
      (entries) => {
        let i = 0;
        entries.forEach((e) => {
          if (!e.isIntersecting) return;
          e.target.style.setProperty("--delay", `${i++ * 60}ms`);
          e.target.classList.add("in");
          io.unobserve(e.target);
        });
      },
      { threshold: 0.01, rootMargin: "0px 0px -4% 0px" }
    );
    items.forEach((el) => {
      el.classList.add("reveal");
      io.observe(el);
    });
    // 万一Observerが発火しなくても、薄いまま残らないようにする保険
    setTimeout(() => items.forEach((el) => el.classList.add("in")), 1500);
  }

  // --- トップページ: カテゴリ絞り込み＋検索 ---
  const tabs = [...document.querySelectorAll(".tab-btn")];
  const searchInput = document.getElementById("search");
  const cards = [...document.querySelectorAll(".card[data-cat]")];
  const emptyMsg = document.getElementById("empty-msg");
  const resultCount = document.getElementById("result-count");
  if (tabs.length && searchInput && cards.length) {
    let currentCat = "all";
    const applyFilter = (animate) => {
      const q = searchInput.value.trim().toLowerCase();
      let visible = 0;
      cards.forEach((card) => {
        const cats = (card.dataset.cat || "").split(/\s+/);
        const matchCat = currentCat === "all" || cats.includes(currentCat);
        const haystack = `${card.textContent} ${card.dataset.search || ""}`.toLowerCase();
        const show = matchCat && (!q || haystack.includes(q));
        card.hidden = !show;
        if (show) {
          visible++;
          if (animate && !reducedMotion) {
            card.classList.remove("reveal", "in", "pop");
            void card.offsetWidth; // アニメーションを最初からやり直す
            card.classList.add("pop");
          }
        }
      });
      if (emptyMsg) emptyMsg.hidden = visible !== 0;
      if (resultCount) {
        resultCount.textContent =
          visible === cards.length && currentCat === "all" && !q
            ? `${visible}件のガイドを表示中`
            : `${visible}件のガイドが条件に一致しています`;
      }
    };
    tabs.forEach((btn) =>
      btn.addEventListener("click", () => {
        tabs.forEach((b) => {
          b.classList.toggle("active", b === btn);
          b.setAttribute("aria-pressed", String(b === btn));
        });
        currentCat = btn.dataset.cat;
        applyFilter(true);
      })
    );
    searchInput.addEventListener("input", () => applyFilter(false));
    document.querySelectorAll("[data-reset-filter]").forEach((btn) =>
      btn.addEventListener("click", () => {
        searchInput.value = "";
        const all = tabs.find((b) => b.dataset.cat === "all");
        if (all) all.click();
        else applyFilter(false);
        searchInput.focus();
      })
    );
    applyFilter(false);
  }

  // --- 表をスマホで縦積みにするための見出し ---
  document.querySelectorAll(".table-wrap table").forEach((table) => {
    const heads = [...table.querySelectorAll("thead th")].map((th) => th.textContent.trim());
    if (!heads.length) return;
    table.classList.add("stack");
    table.querySelectorAll("tbody tr").forEach((tr) =>
      [...tr.cells].forEach((td, i) => (td.dataset.label = heads[i] || ""))
    );
  });

  // --- コピーボタン ---
  document.querySelectorAll(".copy-btn").forEach((btn) => {
    const label = btn.textContent;
    let timer;
    btn.setAttribute("aria-live", "polite");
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

  // --- 目次とトップへ戻るボタン ---
  const toc = document.querySelector("nav.toc");
  const links = toc ? [...toc.querySelectorAll('a[href^="#"]')] : [];
  const top = document.createElement("button");
  top.type = "button";
  top.className = "to-top";
  top.textContent = "↑";
  top.setAttribute("aria-label", "ページの先頭へ戻る");
  top.addEventListener("click", () =>
    window.scrollTo({ top: 0, behavior: reducedMotion ? "auto" : "smooth" })
  );
  document.body.append(top);

  let current;
  const update = () => {
    top.classList.toggle("show", scrollY > 500);
    if (!links.length) return;
    let active = links[0];
    for (const a of links) {
      const sec = document.getElementById(a.hash.slice(1));
      if (sec && sec.getBoundingClientRect().top <= 140) active = a;
    }
    if (innerHeight + scrollY >= document.body.scrollHeight - 4) active = links.at(-1);
    if (active === current) return;
    current?.classList.remove("current");
    current?.removeAttribute("aria-current");
    active.classList.add("current");
    active.setAttribute("aria-current", "location");
    current = active;
    // 横スクロール目次で現在の項目が見える位置に寄せる（ページ自体は動かさない）
    if (toc.scrollWidth > toc.clientWidth) {
      toc.scrollTo({
        left:
          toc.scrollLeft +
          active.getBoundingClientRect().left -
          toc.getBoundingClientRect().left -
          (toc.clientWidth - active.offsetWidth) / 2,
        behavior: reducedMotion ? "auto" : "smooth",
      });
    }
  };
  addEventListener("scroll", update, { passive: true });
  update();
})();
