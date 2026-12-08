(function () {
  const D = JSON.parse(document.getElementById("pd").textContent);
  const rail = document.getElementById("rail");
  const btn = document.getElementById("menuBtn");
  const foot = document.querySelector("footer");

  const setMenu = (open) => {
    rail.classList.toggle("open", open);
    btn.setAttribute("aria-expanded", open);
    btn.setAttribute("aria-label", open ? D.close : D.open);
    document.body.style.overflow = open ? "hidden" : "";
  };

  btn.addEventListener("click", () => setMenu(!rail.classList.contains("open")));

  rail.addEventListener("click", (e) => {
    const a = e.target.closest("a");
    if (a && a.hash) setMenu(false);
  });

  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && rail.classList.contains("open")) {
      setMenu(false);
      btn.focus();
    }
  });

  const mq = matchMedia("(min-width:1000px)");
  const fix = () => {
    foot.style.marginLeft = mq.matches ? "232px" : "0";
    if (mq.matches) setMenu(false);
  };
  mq.addEventListener("change", fix);
  fix();

  const links = [...rail.querySelectorAll("ol a")];
  const spy = new IntersectionObserver(
    (entries) => {
      for (const entry of entries) {
        if (entry.isIntersecting) {
          links.forEach((a) =>
            a.setAttribute("aria-current", a.hash === "#" + entry.target.id)
          );
        }
      }
    },
    { rootMargin: "-45% 0px -50% 0px" }
  );
  document.querySelectorAll("main section[id]").forEach((s) => spy.observe(s));

  const rvObs = new IntersectionObserver(
    (entries) => {
      for (const entry of entries) {
        if (entry.isIntersecting) {
          entry.target.classList.add("in");
          rvObs.unobserve(entry.target);
        }
      }
    },
    { rootMargin: "0px 0px -8% 0px" }
  );
  document.querySelectorAll(".rv").forEach((el) => rvObs.observe(el));

  document.getElementById("copyMail")?.addEventListener("click", async () => {
    const msg = document.getElementById("copyMsg");
    try {
      await navigator.clipboard.writeText("harald.barske@mail.ch");
      msg.textContent = D.copied;
    } catch (_) {
      msg.textContent = D.fail;
    }
  });

  const esc = (t) =>
    String(t).replace(/[&<>"']/g, (ch) =>
      ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;",
      })[ch]
    );

  const pos = [
    ["b", "start"],
    ["t", "start"],
    ["b", "middle"],
    ["t", "middle"],
    ["b", "middle"],
    ["t", "start"],
  ];

  const s = document.getElementById("trajSvg");
  const fig = document.getElementById("fig");

  const draw = () => {
    const W = fig.clientWidth;
    const H = fig.clientHeight;
    if (!W) return;

    const x0 = 12;
    const x1 = W - 150;
    const y0 = H - 58;
    const y1 = 58;
    const Y0 = 1999;
    const Y1 = 2026;

    const X = (y) => x0 + ((y - Y0) / (Y1 - Y0)) * (x1 - x0);
    const Yp = (y) => {
      const t = (y - Y0) / (Y1 - Y0);
      return y0 - (y0 - y1) * Math.pow(t, 1.35);
    };

    let d = "";
    for (let y = Y0; y <= Y1 + 0.001; y += 0.25) {
      d += (d ? "L" : "M") + X(y).toFixed(1) + " " + Yp(y).toFixed(1);
    }

    const xe = X(Y1);
    const ye = Yp(Y1);

    let g = `<path d="M${x0} ${y0 + 30}H${W}" stroke="var(--line)" stroke-dasharray="2 6"/>`;

    let r = `M${X(2000)} ${Yp(2000)}`;
    for (let y = 2000; y <= 2013; y += 0.25) {
      r += `L${X(y).toFixed(1)} ${Yp(y).toFixed(1)}`;
    }

    g += `<path d="${r}" stroke="var(--acc)" stroke-width="7" stroke-linecap="round" opacity=".22" fill="none"/>`;
    g += `<path class="path-anim" d="${d}" stroke="var(--ink)" stroke-width="2" fill="none" style="--len:${Math.ceil(W * 1.3)}"/>`;
    g += `<path d="M${xe} ${ye}l-11 -2l4 8z" fill="var(--ink)" transform="rotate(-24 ${xe} ${ye})"/>`;
    g += `<text x="${xe + 14}" y="${ye + 26}" font-size="14" font-weight="600" fill="var(--acc)">${esc(D.next[0])}</text>`;
    g += `<text x="${xe + 14}" y="${ye + 44}" font-size="12.5" fill="var(--mute)">${esc(D.next[1])}</text>`;
    g += `<circle cx="${X(2013)}" cy="${Yp(2013)}" r="3.5" fill="var(--acc)"/>`;

    D.traj.forEach((p, i) => {
      const px = X(p.y);
      const py = Yp(p.y);
      const [ps, an] = pos[i];
      g += `<circle cx="${px}" cy="${py}" r="6" fill="var(--bg)" stroke="var(--acc)" stroke-width="2.5"/>`;
      const ty = ps === "t" ? py - 34 : py + 26;
      const dx = an === "start" ? -4 : 0;
      g += `<text x="${px + dx}" y="${ty}" text-anchor="${an}" font-size="14.5" font-weight="600" fill="var(--ink)">${p.y} · ${esc(p.n)}</text>`;
      g += `<text x="${px + dx}" y="${ty + 17}" text-anchor="${an}" font-size="12.5" fill="var(--mute)">${esc(p.s)}</text>`;
    });

    s.innerHTML = g;
  };

  const ro = new ResizeObserver(draw);
  if (fig && s) ro.observe(fig);
})();
