"""Static, translated initial frame. The animation and optional experiments are progressive enhancements."""
from pathlib import Path
from html import escape as esc

# Question, facts, controls, cost states, delivered outcomes, supporting links.
COPY = {
'en': 'Which offer|costs less?|A charges SAR 40 per unit plus SAR 900 for delivery. B charges SAR 43 with delivery included.|Units|Compare offers|Illustrated guide|Sample bids · SAR|Before delivery|Delivered total|Delivery|A looks {n} cheaper|A costs {n} less|B costs {n} less|Both cost {n}|Pause|Resume|Replay|Procurement leadership|Privacy|Accessibility|Portfolio|Contact form|Company award',
'ar': 'أيّ العرضين|أقل تكلفة؟|سعر الوحدة في العرض أ ٤٠ ريالًا والتوصيل ٩٠٠ ريال. في العرض ب، سعر الوحدة ٤٣ ريالًا شاملًا التوصيل.|الكمية|قارن عرضين|دليل مصوّر|مثال بالريال السعودي|قبل إضافة التوصيل|الإجمالي مع التوصيل|التوصيل|يبدو العرض أ أقل بمقدار {n}|العرض أ أقل بمقدار {n}|العرض ب أقل بمقدار {n}|العرضان متساويان عند {n}|إيقاف مؤقت|متابعة|إعادة العرض|قيادة المشتريات|الخصوصية|إمكانية الوصول|ملف القيادة|نموذج التواصل|جائزة المنشأة',
'de': 'Welches Angebot|ist günstiger?|A verlangt 40 SAR pro Stück plus 900 SAR für die Lieferung. Bei B sind es 43 SAR inklusive Lieferung.|Stück|Angebote vergleichen|Bildleitfaden|Beispiel · SAR|Vor Lieferkosten|Inkl. Lieferung|Lieferung|A wirkt um {n} günstiger|A ist {n} günstiger|B ist {n} günstiger|Beide kosten {n}|Pause|Weiter|Wiederholen|Einkaufsleitung|Datenschutz|Barrierefreiheit|Portfolio|Kontaktformular|Unternehmenspreis',
'zh-Hans': '哪个报价|总成本更低？|甲方每件 40 里亚尔，另收 900 里亚尔运费。乙方每件 43 里亚尔，含运费。|数量|比较报价|图解指南|示例 · 沙特里亚尔|未计运费|含运费总价|运费|甲方看似便宜 {n}|甲方便宜 {n}|乙方便宜 {n}|两者均为 {n}|暂停|继续|重播|采购领导力|隐私|无障碍|领导履历|联系表单|企业奖项',
'es': '¿Qué oferta|cuesta menos?|A cobra 40 SAR por unidad y 900 SAR por el envío. B cobra 43 SAR por unidad con envío incluido.|Unidades|Comparar ofertas|Guía visual|Ejemplo · SAR|Antes del envío|Total con envío|Envío|A parece costar {n} menos|A cuesta {n} menos|B cuesta {n} menos|Ambas cuestan {n}|Pausar|Continuar|Repetir|Dirección de compras|Privacidad|Accesibilidad|Trayectoria|Formulario de contacto|Premio a la empresa',
'fr': 'Quelle offre|coûte le moins ?|A facture 40 SAR par unité et 900 SAR de livraison. B facture 43 SAR par unité, livraison comprise.|Quantité|Comparer les offres|Guide illustré|Exemple · SAR|Hors livraison|Livraison comprise|Livraison|A semble coûter {n} de moins|A coûte {n} de moins|B coûte {n} de moins|Les deux coûtent {n}|Pause|Reprendre|Rejouer|Direction des achats|Confidentialité|Accessibilité|Parcours|Formulaire de contact|Prix de l’entreprise',
'pt-BR': 'Qual proposta|custa menos?|A cobra 40 SAR por unidade e 900 SAR de frete. B cobra 43 SAR por unidade com frete incluso.|Unidades|Comparar propostas|Guia ilustrado|Exemplo · SAR|Sem frete|Total com frete|Frete|A parece custar {n} a menos|A custa {n} a menos|B custa {n} a menos|Ambas custam {n}|Pausar|Continuar|Repetir|Liderança em compras|Privacidade|Acessibilidade|Trajetória|Formulário de contato|Prêmio da empresa',
'hi': 'किस प्रस्ताव की|कुल लागत कम है?|A का प्रति इकाई मूल्य 40 रियाल है और डिलीवरी शुल्क 900 रियाल है। B का मूल्य डिलीवरी सहित प्रति इकाई 43 रियाल है।|मात्रा|प्रस्तावों की तुलना|सचित्र गाइड|उदाहरण · सऊदी रियाल|डिलीवरी से पहले|डिलीवरी सहित कुल|डिलीवरी|A {n} सस्ता लगता है|A की लागत {n} कम है|B की लागत {n} कम है|दोनों की लागत {n} है|रोकें|जारी रखें|फिर देखें|खरीद नेतृत्व|गोपनीयता|सुगम्यता|अनुभव|संपर्क फ़ॉर्म|कंपनी का पुरस्कार',
'ja': 'どちらの見積もりが|安いでしょうか？|A は単価 40 リヤルで送料が 900 リヤル。B は送料込みで単価 43 リヤルです。|数量|見積もりを比較|図解ガイド|比較例 · SAR|送料を含める前|送料込みの合計|送料|A が {n} 安く見えます|A が {n} 安いです|B が {n} 安いです|どちらも {n} です|一時停止|再開|もう一度|調達リーダーシップ|プライバシー|アクセシビリティ|実績|お問い合わせ|企業の受賞歴'
}
GRAPH = {
'en':'86 stayed closed|12 reopened|2 late|Price saving|Setup fee|Net saving|12 days covered|8 days short',
'ar':'٨٦ بقيت مغلقة|١٢ أُعيد فتحها|٢ متأخران|وفر السعر|رسوم التأسيس|صافي الوفر|تغطية ١٢ يومًا|عجز ٨ أيام',
'de':'86 blieben geschlossen|12 erneut geöffnet|2 verspätet|Preisvorteil|Einrichtung|Nettoersparnis|12 Tage gedeckt|8 Tage fehlen',
'zh-Hans':'86 单保持关闭|12 单重新打开|2 单逾期|价差节省|初装费|净节省|库存可用 12 天|缺货 8 天',
'es':'86 sin reabrir|12 reabiertas|2 tardías|Ahorro bruto|Puesta en marcha|Ahorro neto|12 días cubiertos|Faltan 8 días',
'fr':'86 restées closes|12 rouvertes|2 en retard|Économie brute|Mise en service|Économie nette|12 jours couverts|8 jours de rupture',
'pt-BR':'86 sem reabertura|12 reabertas|2 em atraso|Economia bruta|Implantação|Economia líquida|12 dias cobertos|Faltam 8 dias',
'hi':'86 बंद रहे|12 फिर खुले|2 में देरी|मूल्य बचत|स्थापना शुल्क|शुद्ध बचत|12 दिन का स्टॉक|8 दिन की कमी',
'ja':'86 件は完了を維持|12 件は再対応|2 件は遅延|価格差による削減額|初期費用|純削減額|12 日分の在庫|8 日分の不足'
}
def integer(lang, n):
    """Format the four-digit totals in the worked examples before any scripts run."""
    separator = {'de': '.', 'pt-BR': '.', 'es': '', 'fr': '\u202f', 'ar': '٬'}.get(lang, ',')
    value = ('−' if n < 0 else '') + f'{abs(n):,}'.replace(',', separator)
    if lang == 'ar':
        value = value.translate(str.maketrans('0123456789','٠١٢٣٤٥٦٧٨٩'))
    return value

def guide(lang,i):
    parts=GRAPH[lang].split('|')
    values=[parts[:3],parts[3:6],parts[6:]][i]
    if i == 1:
        labels = [f'<li>{esc(v)} <span class="ss-amount" dir="ltr">{integer(lang, n)}</span></li>'
                  for v, n in zip(values, (9000, -3000, 6000))]
        return '<ul class="ss-key">'+''.join(labels)+'</ul>'
    return '<ul class="ss-key">'+''.join(f'<li>{esc(v)}</li>' for v in values)+'</ul>'


# Keep the headline and actions stationary. Scene labels carry the same meaning
# as the decorative images, including on limited connections and in print.
EDITION = {
    'en': 'Procurement|beyond price.|Compare bids, spot supplier risks and measure the value your contracts deliver.|Total cost|Supplier risk|Net value|Procurement in pictures',
    'ar': 'المشتريات|أبعد من السعر.|قارن العروض، وقيّم مخاطر المورّدين، وقِس القيمة التي تحقّقها عقودك.|التكلفة الكلية|مخاطر المورّدين|قيمة العقود|المشتريات بالصور',
    'de': 'Einkauf ist mehr|als der Preis.|Vergleichen Sie Angebote, erkennen Sie Lieferantenrisiken und messen Sie den Nutzen Ihrer Verträge.|Kosten|Risiken|Wert|Einkauf in Bildern',
    'zh-Hans': '采购决策，|不只看价格。|比较报价，识别供应商风险，衡量合同带来的实际价值。|总成本|供应商风险|合同价值|采购图集',
    'es': 'Compras más allá|del precio.|Compara ofertas, detecta riesgos de proveedores y mide el valor que aportan tus contratos.|Coste total|Riesgo|Valor del contrato|Las compras en imágenes',
    'fr': 'Achats au-delà|du prix.|Comparez les offres, repérez les risques fournisseurs et mesurez la valeur de vos contrats.|Coût total|Risques|Valeur du contrat|Les achats en images',
    'pt-BR': 'Compras além|do preço.|Compare propostas, identifique riscos de fornecedores e avalie o valor gerado pelos seus contratos.|Custo total|Risco|Valor do contrato|Compras em imagens',
    'hi': 'खरीद का फ़ैसला|कीमत से आगे।|प्रस्तावों की तुलना करें, आपूर्तिकर्ताओं से जुड़े जोखिम पहचानें और अनुबंधों से मिले लाभ को मापें।|कुल लागत|आपूर्ति जोखिम|अनुबंध का मूल्य|चित्रों में खरीद',
    'ja': '調達の判断を、|価格の先へ。|見積もりを比較し、サプライヤーのリスクを見極め、契約の成果を測りましょう。|総コスト|供給リスク|契約の価値|写真で見る調達',
}
SCENES = ('voyage', 'assembly', 'sunrise')
SIZES = (720, 864, 1100, 1672)
FILES = {}

def install(stage):
    import hashlib
    folder = Path(__file__).with_name('photos')
    for name in ['voyage.jpg']+[f'{scene}-{w}.webp' for scene in SCENES for w in SIZES]:
        data = (folder / name).read_bytes()
        parts = Path(name)
        digest = hashlib.sha256(data).hexdigest()[:18]
        link = f'/assets/v/{parts.stem}-{digest}{parts.suffix}'
        (stage/link[1:]).write_bytes(data)
        FILES[name] = link

def harbor(lang,route,svg,person):
    s=COPY[lang].split('|')
    first,second,summary,*labels=EDITION[lang].split('|')
    if lang in ('en','ar'):
        ar=lang=='ar'
        left='رحلة المشتريات' if ar else 'Procurement journey'
        actions=f'''<a id="ds-begin" href="{route(lang,'procurement-journey')}">{left}{svg("arrow",20)}</a><a id="ds-edit" href="{route(lang,'compare')}">{svg("compare",20)}{esc(s[4])}</a>'''
    else:
        actions=f'''<a id="ds-edit" href="{route(lang,'compare')}">{esc(s[4])}{svg("arrow",20)}</a>
    <a href="{route(lang,'field-guide')}">{svg("book",20)}{esc(s[5])}</a>'''
    frames,buttons=[],[]
    for i,key in enumerate(SCENES):
        src=FILES[key+'-1100.webp']
        variants=', '.join(f'{FILES[key+"-"+str(w)+".webp"]} {w}w' for w in SIZES)
        props=f'data-srcset="{variants}" data-src="{src}"' if i else f'fetchpriority="high" srcset="{variants}" src="{src}"'
        frames.append(f'<img width="1672" height="941" sizes="100vw" {props} alt="" class="ds-photo ds-{key}">')
        number='٠'+str(i+1).translate(str.maketrans('123','١٢٣')) if lang=='ar' else f'0{i+1}'
        buttons.append(f'<button type="button" data-scene="{i}" aria-pressed="{str(i==0).lower()}"><i aria-hidden="true">{number}</i><span>{esc(labels[i])}</span></button>')
    return f'''<section id="harbor" class="ds-harbor" aria-labelledby="v3-question" data-locale="{lang}">
    <div class="ds-film" aria-hidden="true">{''.join(frames)}</div>
    <div class="w-max ds-layout"><div class="ds-lead">
    <a class="ds-person" rel="author" href="{route(lang,'about')}"><span>{person}</span>{svg("arrow",17)}</a>
    <h1 id="v3-question">{esc(first)} <em>{esc(second)}</em></h1><p>{esc(summary)}</p>
    <div class="ds-links">{actions}</div></div>
    <div class="ds-reel" role="group" aria-label="{esc(labels[3])}" hidden>
    <button id="ds-play" type="button" aria-label="{esc(s[15])}" data-pause="{esc(s[14])}" data-play="{esc(s[15])}"><svg viewBox="0 0 20 20" aria-hidden="true" width="19" height="19" fill="currentColor"><path id="ds-symbol" d="M5 2L18 10L5 18Z"/></svg></button>
    {''.join(buttons)}</div></div></section>'''


EDIT_COST = {
    'en':'Edit costs', 'ar':'عدّل التكاليف', 'de':'Kosten ändern', 'zh-Hans':'调整成本',
    'es':'Editar costes', 'fr':'Modifier les coûts', 'pt-BR':'Editar custos',
    'hi':'लागत बदलें', 'ja':'費用を変更',
}

def sample(lang,route,svg):
    s=COPY[lang].split('|')
    assert len(s)==23
    ar=lang=='ar'
    local=lambda n:integer(lang,n)
    a,b=('أ','ب') if ar else ('甲','乙') if lang=='zh-Hans' else ('A','B')
    digits='ريال' if ar else 'SAR'
    picks=''.join(f'<button type="button" data-units="{v}" aria-pressed="{str(v==200).lower()}">{local(v)}</button>' for v in (200,300,400))
    def row(name,id_,unit,value):
        freight=(' + '+local(900)) if id_=='a' else ''
        stripe='<i class="ds-charge"></i>' if id_=='a' else ''
        return f'<div class="ds-price"><span>{name} · <bdi dir="ltr"><span class="ds-qty">{local(200)}</span> × {local(unit)}<span class="ds-plus">{freight}</span></bdi></span><b id="ds-{id_}">{local(value)} {digits}</b></div><div class="ds-track" aria-hidden="true"><i id="ds-bar-{id_}"></i>{stripe}</div>'
    return f'''<section id="quick-cost" class="ds-example w-max" aria-labelledby="ds-question">
    <div class="ds-intro"><strong>{s[6]}</strong><h2 id="ds-question">{s[0]} {s[1]}</h2><p>{s[2]}</p>
    <div class="ds-picks" role="group" aria-labelledby="ds-units" hidden><strong id="ds-units">{s[3]}</strong>{picks}</div>
    </div><div class="ds-card">
    <div class="ds-chart"><div class="ds-tag"><span id="ds-stage">{s[8]}</span><span class="ds-charge-label">{s[9]} +{local(900)}</span></div>
    {row(a,'a',40,8900)}{row(b,'b',43,8600)}</div>
    <div class="ds-outcome"><div class="ds-result" role="status" aria-atomic="true" data-labels="{esc('|'.join(s[7:17]))}">{svg('compare',25)}<span>{s[12].format(n=local(300)+' '+digits)}</span></div>
    <a href="{route(lang,'compare')}" id="ds-open">{esc(EDIT_COST[lang])}{svg('arrow',17)}</a></div></div>
    </section>'''
