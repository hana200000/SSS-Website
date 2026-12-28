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


# The read-only explanation must be present even when the script never arrives.
_MESSAGES = {
    "en": ("This example is read-only until the calculator loads. If you cannot edit the numbers, use the workbook.", "Open Excel workbook", "Prepare a decision memo", "Could not open that page. Your entries are still here. Please try again."),
    "ar": ("هذا المثال للقراءة فقط إلى أن تُحمّل الحاسبة. إذا تعذّر تعديل الأرقام، استخدم ملف إكسل.", "فتح ملف إكسل", "إعداد مذكرة القرار", "تعذّر فتح الصفحة. مدخلاتك محفوظة هنا. حاول مرة أخرى."),
    "de": ("Bis der Rechner geladen ist, bleibt das Beispiel schreibgeschützt. Wenn sich die Zahlen nicht ändern lassen, nutzen Sie die Excel-Datei.", "Excel-Datei öffnen", "Entscheidungsvorlage erstellen", "Die Seite konnte nicht geöffnet werden. Ihre Eingaben bleiben auf dieser Seite. Bitte erneut versuchen."),
    "zh-Hans": ("计算器加载完成前，此示例为只读。如果无法修改数字，请使用工作簿。", "打开 Excel 工作簿", "编写决策备忘录", "页面无法打开。您的输入仍保留在此页，请重试。"),
    "es": ("Este ejemplo es de solo lectura hasta que se cargue la calculadora. Si no puede cambiar las cifras, utilice el archivo de Excel.", "Abrir el archivo de Excel", "Preparar una nota de decisión", "No se pudo abrir la página. Sus datos siguen aquí. Vuelva a intentarlo."),
    "fr": ("Cet exemple est en lecture seule pendant le chargement du calculateur. Si vous ne pouvez pas modifier les chiffres, utilisez le classeur Excel.", "Ouvrir le classeur Excel", "Préparer une note de décision", "Impossible d’ouvrir la page. Vos données sont toujours ici. Veuillez réessayer."),
    "pt-BR": ("Este exemplo é somente para leitura até a calculadora carregar. Se não puder editar os números, use a planilha.", "Abrir a planilha do Excel", "Preparar uma nota de decisão", "Não foi possível abrir a página. Seus dados continuam aqui. Tente novamente."),
    "hi": ("कैलकुलेटर लोड होने तक यह उदाहरण केवल पढ़ने के लिए है। अगर आप संख्याएँ नहीं बदल पा रहे हैं, तो एक्सेल फ़ाइल का उपयोग करें।", "एक्सेल फ़ाइल खोलें", "निर्णय का मसौदा बनाएँ", "पेज नहीं खुल सका। आपके दर्ज किए हुए मान यहीं हैं। फिर कोशिश करें।"),
    "ja": ("計算ツールの読み込みが終わるまで、この例は読み取り専用です。数値を変更できない場合は、Excel ファイルをご利用ください。", "Excel ファイルを開く", "決裁用メモを作成", "ページを開けませんでした。入力内容はこのページに残っています。もう一度お試しください。"),
}


def render(lang, c):
    """Return the calculator body. The host page supplies the H1, summary and guide."""
    notice, workbook, memo, failure = map(escape, _MESSAGES[lang])
    destination = 'ar' if lang == 'ar' else 'en'
    suffix = '' if lang in ('en', 'ar') else ' · English'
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
      <p class="cw-fallback" id="cw-fallback">{notice}
        <a href="/assets/templates/bid-{destination}.xlsx" download>{workbook}{suffix}</a>
      </p>
      <p class="cw-fallback" id="cw-retry" role="alert" hidden>{failure}</p>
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
            <p class="cw-count">{t("qty")} <bdi id="cw-count" dir="ltr">{_number(200, lang)}</bdi></p>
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
        <button type="button" class="cw-memo" id="cw-memo" hidden>{memo}{suffix}</button>
      </div>
    </section>"""
