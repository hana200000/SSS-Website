(() => {
  "use strict";

  function start(snapshot) {
    const root = document.querySelector(".cw-widget");
    if (!root || root.dataset.ready === "true") return;
    const el = name => root.querySelector("#cw-" + name);
    const lang = root.lang;
    const locale = lang === "ar" ? "ar-SA-u-nu-arab" : lang;
    const money = new Intl.NumberFormat(locale, {
      minimumFractionDigits: 2, maximumFractionDigits: 2
    });
    const comma = ["de", "fr", "es", "pt-BR"].includes(lang);
    const inputs = ["qty", "unit-a", "fee-a", "unit-b", "fee-b"].map(el);
    const reset = el("reset");
    const results = el("result");
    const error = el("error");
    const label = el("label");
    const winner = el("winner");
    const memo = el("memo");
    const invalidOnArrival = new Set();

    function normalize(text) {
      return text.trim()
        .replace(/[\u061c\u200e\u200f]/gu, "")
        .replace(/[٠-٩۰-۹०-९０-９]/gu, digit => {
          const code = digit.codePointAt(0);
          const start = code >= 0xff10 ? 0xff10 : code >= 0x966 ? 0x966 :
            code >= 0x6f0 ? 0x6f0 : 0x660;
          return String(code - start);
        })
        .replace(/．/gu, ".").replace(/，/gu, ",");
    }

    // Parse the decimal string before arithmetic. Never round an over-precise amount.
    // Accept localized grouping only when groups are complete and unambiguous.
    function read(input, index) {
      if (invalidOnArrival.has(input)) return null;
      const quantity = index === 0;
      const text = normalize(input.value);
      if (!text || text.length > 32) return null;
      const separator = text.includes("٫") ? "٫" :
        comma && text.includes(",") ? "," : ".";
      const parts = text.split(separator);
      if (parts.length > 2 || (parts.length === 2 &&
          (quantity || !/^[0-9]{1,2}$/.test(parts[1])))) return null;
      let whole = parts[0];
      if (/^[0-9]{1,3}(?:٬[0-9]{3})+$/.test(whole)) {
        whole = whole.replaceAll("٬", "");
      } else if (/^[0-9]{1,3}(?:[ \u00a0\u202f][0-9]{3})+$/.test(whole)) {
        whole = whole.replace(/[ \u00a0\u202f]/gu, "");
      } else if (!comma && (/^[0-9]{1,3}(?:,[0-9]{3})+$/.test(whole) ||
          (lang === "hi" && /^[0-9]{1,2}(?:,[0-9]{2})+,[0-9]{3}$/.test(whole)))) {
        whole = whole.replaceAll(",", "");
      } else if (separator === "," && /^[0-9]{1,3}(?:\.[0-9]{3})+$/.test(whole)) {
        whole = whole.replaceAll(".", "");
      }
      if (!/^[0-9]+$/.test(whole)) return null;
      const integer = Number(whole);
      if (integer > 1000000) return null;
      if (quantity) return integer >= 1 ? integer : null;
      const cents = integer * 100 + Number((parts[1] || "").padEnd(2, "0"));
      return cents <= 100000000 ? cents : null;
    }

    function update() {
      const values = inputs.map(read);
      let invalid = false;
      inputs.forEach((input, i) => {
        if (values[i] === null) {
          input.setAttribute("aria-invalid", "true");
          input.setAttribute("aria-describedby", error.id);
          invalid = true;
        } else {
          input.removeAttribute("aria-invalid");
          input.removeAttribute("aria-describedby");
        }
      });
      results.hidden = invalid;
      memo.hidden = invalid;
      error.hidden = !invalid;
      if (invalid) {
        results.removeAttribute("data-lower");
        return;
      }

      const [qty, unitA, feeA, unitB, feeB] = values;
      // Even the largest total (100,000,100,000,000 cents) is an exact safe integer.
      const a = qty * unitA + feeA;
      const b = qty * unitB + feeB;
      const lower = a === b ? "tie" : a < b ? "a" : "b";
      const max = Math.max(a, b);
      results.dataset.lower = lower;
      el("count").textContent = qty.toLocaleString(locale);
      for (const [key, amount] of [["a", a], ["b", b]]) {
        el("total-" + key).textContent = money.format(amount / 100);
        el("bar-" + key).setAttribute("width", max ? String(amount / max * 1000) : "0");
      }
      el("gap").textContent = money.format(Math.abs(a - b) / 100);
      label.textContent = lower === "tie" ? root.dataset.equalLabel : root.dataset.lowerLabel;
      winner.hidden = lower === "tie";
      winner.textContent = winner.hidden ? "" : el("name-" + lower).textContent;
    }


    const inputNumber = new Intl.NumberFormat(locale, {useGrouping:false, maximumFractionDigits:2});
    const lesson = /^#example-([1-9][0-9]{1,3})$/.exec(location.hash);
    if (snapshot) {
      inputs.forEach((input,i) => {
        const {value,raw} = snapshot[i];
        // A malformed decimal or group can mean a different number in another locale.
        // Keep invalid text visibly invalid until its owner revises it.
        if (value === null) {
          invalidOnArrival.add(input);
          input.value = raw;
        } else {
          input.value = inputNumber.format(i ? value / 100 : value);
        }
      });
    } else if (location.hash.startsWith("#example-")) {
      const q = lesson && Number(lesson[1]);
      inputs[0].value = q && q >= 50 && q <= 1000 ? inputNumber.format(q) : "";
      history.replaceState(null, "", location.pathname);
      for (const link of document.querySelectorAll('a[hreflang][href*="#example-"]')) link.hash = "";
    }

    function recover() {
      const alert = el("retry");
      alert.hidden = false;
      alert.scrollIntoView({block:"nearest"});
    }

    // A different route has its own navigation, styles, reading direction and
    // scripts. Load only the allow-listed public page, then move the five
    // inputs directly between controls. Keep visitor values out of URLs, DOM
    // strings, requests, history state and all browser storage.
    let pending = null;
    const paths = new Map(["en","ar","zh-Hans","de","fr","es","pt-BR","hi","ja"].map(l =>
      [(l === "en" ? "/" : "/" + l.toLowerCase() + "/") + "compare/", l]));
    async function change(path, targetLang, trigger, isMemo) {
      if (pending) return;
      const ac = new AbortController();
      pending = ac;
      const timer = setTimeout(() => ac.abort(), 12000);
      trigger.setAttribute("aria-busy", "true");
      el("retry").hidden = true;
      try {
        const response = await fetch(path, {
          mode:"same-origin", redirect:"error", referrerPolicy:"no-referrer", signal:ac.signal
        });
        if (!response.ok || !response.headers.get("Content-Type")?.includes("text/html")) throw Error();
        const page = new DOMParser().parseFromString(await response.text(), "text/html");
        if (!root.isConnected) return;
        if (ac.signal.aborted) throw Error();
        const host = page.querySelector(isMemo ? "#decision" : ".cw-widget");
        const scripts = Array.from(page.querySelectorAll("script[src]"));
        const moduleOrder = isMemo ? ["page","large-type","world"] :
          ["en","ar"].includes(targetLang) ? ["tools","cost_widget","world"] : ["cost_widget","world"];
        const href = page.querySelector('link[rel="canonical"]')?.getAttribute("href");
        if (!host || page.documentElement.lang !== targetLang ||
            href !== "https://ss-sphere.com" + path ||
            page.querySelector("base, iframe, object, embed, script:not([src]):not([type='application/ld+json'])") ||
            scripts.length !== moduleOrder.length ||
            !scripts.every((script,i) => {
              const match = /^\/assets\/v\/([\w-]+)-[a-f0-9]{18,20}\.js$/.exec(script.getAttribute("src"));
              return match && match[1] === moduleOrder[i];
            })) throw Error();
        if (!isMemo && (host.lang !== targetLang || !host.querySelector("#cw-memo") ||
            !inputs.every(input => page.getElementById(input.id)?.readOnly))) throw Error();
        // Capture at activation time, after the network wait. Edits made
        // during a slow response must survive too.
        const state = inputs.map((input,i) => ({value:read(input,i), raw:input.value}));
        if (isMemo && state.some(x => x.value === null)) return;
        const original = document.documentElement;
        const previousPath = location.pathname;
        const sources = scripts.map(s => s.getAttribute("src"));
        scripts.forEach(s => s.remove());
        const previousSources = Array.from(document.scripts, s => s.getAttribute("src")).filter(Boolean);
        const previousHost = root.cloneNode(true);
        previousHost.removeAttribute("data-ready");
        previousHost.querySelector("#cw-memo").removeAttribute("aria-busy");
        const install = (html, url, sources, restore) => {
          // Recreate the document lifetime without writing arbitrary HTML. This
          // clears old global handlers before initializing the new locale.
          document.open();
          // A literal doctype keeps the new parser in standards mode. Neither
          // fetched markup nor visitor inputs pass through this sink.
          document.write("<!doctype html><html><head></head><body></body></html>");
          document.documentElement.replaceWith(html);
          history.replaceState(null, "", url);
          if (restore) start(state);
          const body = document.body;
          body.inert = true;
          let timeout;
          const deadline = new Promise((_,reject) => {
            timeout = setTimeout(() => reject(new Error("Page did not initialize")), 8000);
          });
          const loaded = Promise.all(sources.filter(s => !s.includes("/cost_widget-")).map(src => new Promise((ok,fail) => {
            const script = document.createElement("script");
            script.async = false;
            script.onload = ok;
            script.onerror = fail;
            script.src = src;
            document.head.append(script);
          })));
          return Promise.race([loaded, deadline]).finally(() => {
            clearTimeout(timeout);
            body.inert = false;
            document.close();
          });
        };
        try {
          await install(page.documentElement, path, sources, !isMemo);
          if (isMemo) {
            const accepted = !host.dispatchEvent(new CustomEvent("ss-quick-check", {
              cancelable:true, detail:state.map(item => item.value)
            }));
            if (!accepted) throw Error();
          } else {
            const focus = document.getElementById("cw-qty");
            focus.focus({preventScroll:true});
            window.scrollTo({top:0,behavior:"instant"});
          }
        } catch {
          if (original === document.documentElement) throw Error();
          original.querySelectorAll("script[src]").forEach(s => s.remove());
          root.replaceWith(previousHost);
          await install(original, previousPath, previousSources, true).catch(() => {});
          previousHost.querySelector("#cw-retry").hidden = false;
          previousHost.querySelector("#cw-qty").focus();
        }
      } catch {
        if (root.isConnected) recover();
      } finally {
        clearTimeout(timer);
        trigger.removeAttribute("aria-busy");
        pending = null;
      }
    }

    document.addEventListener("click", event => {
      const link = event.target.closest("a[hreflang]");
      if (!link || event.defaultPrevented || event.button !== 0 ||
          event.altKey || event.metaKey || event.ctrlKey || event.shiftKey ||
          (link.target && link.target !== "_self") || link.origin !== location.origin ||
          !paths.has(link.pathname) || paths.get(link.pathname) !== link.hreflang) return;
      event.preventDefault();
      event.stopPropagation();
      change(link.pathname, link.hreflang, link, false);
    }, true);
    window.addEventListener("pagehide", () => pending?.abort());
    memo.addEventListener("click", () => {
      const ar = lang === "ar";
      change(ar ? "/ar/decision/" : "/decision/", ar ? "ar" : "en", memo, true);
    });


    inputs.forEach(input => {
      input.readOnly = false;
      input.addEventListener("input", () => {
        invalidOnArrival.delete(input);
        update();
      });
    });
    reset.disabled = false;
    reset.addEventListener("click", () => {
      invalidOnArrival.clear();
      inputs.forEach(input => { input.value = input.defaultValue; });
      update();
    });
    window.addEventListener("pageshow", update);
    update();
    root.dataset.ready = "true";
    el("fallback").hidden = true;
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", () => start(), { once: true });
  } else {
    start();
  }
})();
