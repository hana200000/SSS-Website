(() => {
  "use strict";

  function start() {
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
      for (const [key, amount] of [["a", a], ["b", b]]) {
        el("total-" + key).textContent = money.format(amount / 100);
        el("bar-" + key).setAttribute("width", max ? String(amount / max * 1000) : "0");
      }
      el("gap").textContent = money.format(Math.abs(a - b) / 100);
      label.textContent = lower === "tie" ? root.dataset.equalLabel : root.dataset.lowerLabel;
      winner.hidden = lower === "tie";
      winner.textContent = winner.hidden ? "" : el("name-" + lower).textContent;
    }

    inputs.forEach(input => {
      input.readOnly = false;
      input.addEventListener("input", update);
    });
    reset.disabled = false;
    reset.addEventListener("click", () => {
      inputs.forEach(input => { input.value = input.defaultValue; });
      update();
    });
    window.addEventListener("pageshow", update);
    update();
    root.dataset.ready = "true";
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", start, { once: true });
  } else {
    start();
  }
})();
