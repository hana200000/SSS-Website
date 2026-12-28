"""Static worked example with progressive enhancement. Assets are linked externally."""

from html import escape


def _number(value, lang, money=False):
    # Only the five small defaults and the three initial totals are rendered here.
    if money:
        group = {"fr": "\u202f", "es": "", "de": ".", "pt-BR": ".", "ar": "٬"}.get(lang, ",")
        point = "٫" if lang == "ar" else "," if lang in ("de", "fr", "es", "pt-BR") else "."
        result = f"{value:,}".replace(",", group) + point + "00"
    else:
        result = str(value)
    if lang == "ar":
        return result.translate(str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩"))
    return result


def _icon(name):
    paths = {
        "qty": "M3 7l9-5 9 5v10l-9 5-9-5ZM3 7l9 5 9-5m-9 5v10M7.5 4.5l9 5",
        "cost": "M3 20h18M5 16v-5h3v5zm6 0V4h3v12zm6 0V8h3v8z",
        "reset": "M3 4v6h6M3.3 10A9 9 0 1 1 5 18",
    }
    return (f'<svg class="cw-icon" aria-hidden="true" focusable="false" viewBox="0 0 24 24">'
            f'<path d="{paths[name]}"/></svg>')


def render(lang, c):
    """Return the calculator body. The host page supplies the H1, summary and guide."""
    def t(key):
        return escape(c[key], quote=True)

    def field(kind, label, value, offer=""):
        key = kind + ("-" + offer if offer else "")
        mode = "decimal" if offer else "numeric"
        named = f' aria-labelledby="cw-label-{key} cw-name-{offer}"' if offer else ""
        icon = "" if offer else _icon("qty")
        return f"""<div class="cw-field">
          <label id="cw-label-{key}" for="cw-{key}">{icon}{t(label)}</label>
          <input type="text" id="cw-{key}" inputmode="{mode}" dir="ltr"{named}
            autocomplete="off" spellcheck="false" readonly value="{_number(value, lang)}">
        </div>"""

    def offer(key, unit, fee):
        return f"""<fieldset class="cw-offer">
          <legend id="cw-name-{key}">{t(key)}</legend>
          <div class="cw-pair">
            {field("unit", "unit", unit, key)}
            {field("fee", "delivery", fee, key)}
          </div>
        </fieldset>"""

    def line(key, total):
        width = round(total * 1000 / 8900, 3)
        return f"""<div class="cw-line">
          <div class="cw-caption"><span>{t(key)}</span>
            <bdi id="cw-total-{key}" dir="ltr">{_number(total, lang, True)}</bdi>
          </div>
          <svg class="cw-plot" viewBox="0 0 1000 16" preserveAspectRatio="none"
            aria-hidden="true" focusable="false">
            <rect id="cw-bar-{key}" x="0" y="0" width="{width}" height="16"/>
          </svg>
        </div>"""

    return f"""<section class="cw-widget" lang="{escape(lang, quote=True)}" aria-label="{t('title')}"
      data-lower-label="{t('lower')}" data-equal-label="{t('tie')}">
      <div class="cw-controls">
        <div class="cw-top">
          {field("qty", "qty", 200)}
          <button type="button" class="cw-reset" id="cw-reset" disabled>{_icon("reset")}{t("reset")}</button>
        </div>
        {offer("a", 40, 900)}
        {offer("b", 43, 0)}
      </div>
      <div class="cw-panel">
        <h2 class="cw-heading">{_icon("cost")}{t("cost")}</h2>
        <p class="cw-formula">{t("formula")}</p>
        <p id="cw-error" class="cw-error" role="alert" hidden>{t("invalid")}</p>
        <div role="status" aria-live="polite" aria-atomic="true">
          <div class="cw-results" id="cw-result" data-lower="b">
            {line("a", 8900)}
            {line("b", 8600)}
            <div class="cw-bottom">
              <div><span id="cw-label">{t("lower")}</span>
                <strong id="cw-winner">{t("b")}</strong>
              </div>
              <div><span>{t("gap")}</span>
                <bdi id="cw-gap" dir="ltr">{_number(300, lang, True)}</bdi>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>"""
