"""Condensed hypothetical examples from the published bilingual field notes.

Card order is renewal, savings and supplier risk.
"""

FIELD = {
    "en": {
        "label": "Field guide",
        "title": "Three checks before you sign",
        "intro": "Test the maintenance report, the savings estimate and the stock promise before committing to a supplier.",
        "test": "What to check",
        "sources": "Full examples are available in English and Arabic.",
        "cards": [
            (
                "Maintenance renewal", "98%",
                "Suppose 98 of 100 work orders due this month closed on time. During 30 days of follow-up per order, 12 reopened, leaving 86 that met both conditions.",
                "Match asset numbers and fault codes to the repair notes. Check whether a new ticket conceals a repeat fault.",
            ),
            (
                "Net savings", "SAR 6,000",
                "Suppose you buy 900 units at SAR 110 each instead of SAR 120 in one period, excluding VAT. Subtract a separate SAR 3,000 setup fee from the SAR 9,000 price saving to estimate SAR 6,000 net.",
                "Reprice the actual quantity at the old rate. Check invoices and the ledger with Finance so the setup fee counts once.",
            ),
            (
                "Shared inventory", "8 days",
                "Suppose two suppliers reserve 800 and 600 units but count the same 200 twice. The 1,200 usable units last 12 days at 100 per day, leaving days 13–20 uncovered if replacements are usable at the start of day 21.",
                "Check the lot numbers and release rights with the warehouse. Ask when the first shift can actually use the replacement parts.",
            ),
        ],
    },
    "ar": {
        "label": "دليل عملي",
        "title": "ثلاث مراجعات قبل التوقيع",
        "intro": "راجع تقرير الصيانة وتقدير الوفورات وحجوزات المخزون قبل الالتزام مع المورّد.",
        "test": "ما الذي تتحقّق منه؟",
        "sources": "الأمثلة الكاملة متاحة بالعربية والإنجليزية.",
        "cards": [
            (
                "تجديد عقد الصيانة", "٩٨٪",
                "لنفترض أن فريق الصيانة أغلق في الموعد ٩٨ أمرًا من أصل ١٠٠ أمر عمل مستحق خلال الشهر. وبعد متابعة كل أمر ٣٠ يومًا كاملة، تبيّن أن ١٢ أمرًا أُعيد فتحها، فاستوفى ٨٦ أمرًا الشرطين معًا.",
                "طابق رقم الأصل ورمز العطل مع ملاحظات الفني. وتحقّق مما إذا كان بلاغ جديد يخصّ عطلًا متكرّرًا.",
            ),
            (
                "صافي الوفر", "٦٬٠٠٠ ريال",
                "في مثال افتراضي لفترة واحدة قبل ضريبة القيمة المضافة، اشترت الجهة ٩٠٠ وحدة بسعر ١١٠ ريالات للوحدة بدلًا من ١٢٠ ريالًا. وفّر خفض السعر ٩٬٠٠٠ ريال، وبعد خصم رسوم تهيئة منفصلة قدرها ٣٬٠٠٠ ريال بلغ صافي الوفر التقديري ٦٬٠٠٠ ريال سعودي.",
                "احسب تكلفة الكمية الفعلية بالسعر السابق. وراجع الفواتير ودفتر الأستاذ مع فريق المالية حتى تُحتسب رسوم التهيئة مرة واحدة.",
            ),
            (
                "تداخل حجوزات المخزون", "٨ أيام",
                "لنفترض أن مورّدين حجزا ٨٠٠ وحدة و٦٠٠ وحدة، واحتسب كلاهما الوحدات الـ٢٠٠ نفسها. تكفي الوحدات الـ١٬٢٠٠ المتاحة ١٢ يومًا باستهلاك ١٠٠ وحدة يوميًا، ويمتد العجز من اليوم ١٣ حتى نهاية اليوم ٢٠ إذا أصبحت الشحنة البديلة جاهزة للاستخدام في بداية اليوم ٢١.",
                "راجع أرقام الدفعات وصلاحيات الصرف مع أمين المستودع. وحدّد أول وردية يمكنها استخدام القطع البديلة.",
            ),
        ],
    },
    "de": {
        "label": "Praxisleitfaden",
        "title": "Drei Prüfungen vor der Unterschrift",
        "intro": "Prüfen Sie Wartungsberichte, Einsparungen und Bestandszusagen, bevor Sie sich vertraglich binden.",
        "test": "Prüfschritt",
        "sources": "Die vollständigen Beispiele sind auf Englisch und Arabisch verfügbar.",
        "cards": [
            (
                "Wartungsvertrag verlängern", "98 %",
                "Angenommen, von 100 fälligen Aufträgen wurden 98 fristgerecht abgeschlossen. In den jeweils folgenden 30 Tagen wurden 12 davon erneut geöffnet, sodass 86 beide Kriterien erfüllten.",
                "Gleichen Sie Anlagennummer und Fehlercode mit den Reparaturberichten ab. Taucht derselbe Fehler unter einer neuen Auftragsnummer auf?",
            ),
            (
                "Nettoeinsparung", "6.000 SAR",
                "In einer beispielhaften Abrechnungsperiode kosten 900 Stück je 110 statt 120 SAR, jeweils ohne Mehrwertsteuer. Von 9.000 SAR Preisvorteil bleiben nach 3.000 SAR gesonderten Einrichtungskosten geschätzt 6.000 SAR.",
                "Bewerten Sie die tatsächliche Menge zum alten Preis. Gleichen Sie Rechnungen und Hauptbuch mit der Finanzabteilung ab, um die Einrichtungskosten nur einmal anzusetzen.",
            ),
            (
                "Doppelt gezählter Bestand", "8 Tage",
                "Angenommen, zwei Lieferanten reservieren 800 und 600 Stück, davon 200 doppelt. Die 1.200 verfügbaren Teile reichen bei 100 pro Tag für 12 Tage, doch der Nachschub ist erst zu Beginn von Tag 21 nutzbar.",
                "Klären Sie mit dem Lager die Chargennummern und Freigaberechte. Ab welcher Schicht lassen sich die Ersatzteile einsetzen?",
            ),
        ],
    },
    "zh-Hans": {
        "label": "实务指南",
        "title": "签约前先核实三件事",
        "intro": "签约前，核实维修记录、节省金额和供应商承诺的库存。",
        "test": "核查要点",
        "sources": "完整案例提供英语和阿拉伯语版本。",
        "cards": [
            (
                "维保合同续签", "98%",
                "假设当月到期的 100 张工单中有 98 张按时关闭。每张工单关闭后跟踪 30 天，发现其中 12 张重新开启，只有 86 张既按时关闭又未重新开启。",
                "将设备编号和故障代码与维修记录逐一核对。看看同一故障是否换了工单号再次报修。",
            ),
            (
                "预计净节省额", "6,000 SAR",
                "假设在同一核算期内，实际采购 900 件，单价从 120 降至 110 沙特里亚尔（SAR），均不含增值税。降价节省 9,000 SAR，扣除另付的 3,000 SAR 一次性设置费，预计净节省 6,000 SAR。",
                "用原单价重算实际采购量的成本。与财务部门核对发票和总账，确保设置费只计一次。",
            ),
            (
                "重复预留库存", "8 天",
                "假设两家供应商分别预留 800 件和 600 件，其中 200 件重复计算。实际可用的 1,200 件按每天 100 件计算只够用 12 天，如果补货到第 21 天开始时才能使用，第 13 至 20 天就会缺货。",
                "与仓库核对批次号和放行权限，并确认哪个班次最早能用上替换零件。",
            ),
        ],
    },
    "fr": {
        "label": "Guide pratique",
        "title": "Trois vérifications avant de signer",
        "intro": "Examinez le bilan de maintenance, les économies annoncées et les stocks promis avant de vous engager.",
        "test": "Point à vérifier",
        "sources": "Les exemples complets sont disponibles en anglais et en arabe.",
        "cards": [
            (
                "Renouvellement du contrat de maintenance", "98 %",
                "Supposons que 98 des 100 interventions prévues ce mois-ci aient été clôturées à temps. Le suivi de chaque dossier pendant 30 jours révèle 12 réouvertures, soit 86 dossiers qui satisfont aux deux critères.",
                "Rapprochez les numéros des équipements et les codes de panne des comptes rendus techniques. Une nouvelle demande peut masquer une panne récurrente.",
            ),
            (
                "Économie nette estimée", "6 000 SAR",
                "Dans cet exemple, on achète sur une même période 900 unités à 110 SAR au lieu de 120 SAR l’unité, hors TVA. Une fois déduits les 3 000 SAR de frais de mise en place facturés à part, les 9 000 SAR économisés sur le prix donnent un gain net estimé à 6 000 SAR.",
                "Recalculez le coût de la quantité achetée à l’ancien tarif. Avec le service financier, comparez les factures au grand livre pour ne compter les frais qu’une fois.",
            ),
            (
                "Stocks réservés en double", "8 jours",
                "Supposons que deux fournisseurs réservent 800 et 600 unités, dont 200 en commun. À raison de 100 par jour, les 1 200 unités disponibles couvrent 12 jours, laissant les jours 13 à 20 sans stock si le réapprovisionnement est utilisable au début du 21ᵉ jour.",
                "Vérifiez les numéros de lot et les autorisations de sortie avec l’entrepôt. Quelle équipe pourra utiliser les pièces de rechange en premier, et à quel moment ?",
            ),
        ],
    },
    "es": {
        "label": "Guía práctica",
        "title": "Tres comprobaciones antes de firmar",
        "intro": "Revisa el informe de mantenimiento, el ahorro estimado y las reservas de inventario antes de comprometerte con un proveedor.",
        "test": "Qué comprobar",
        "sources": "Los ejemplos completos están disponibles en inglés y árabe.",
        "cards": [
            (
                "Renovación del contrato de mantenimiento", "98 %",
                "Supón que se cerraron a tiempo 98 de las 100 órdenes de trabajo que vencían ese mes. Tras seguir cada una durante 30 días, se detectaron 12 reaperturas, por lo que 86 cumplieron ambos criterios.",
                "Coteja el número de equipo y el código de avería con las notas del técnico. Comprueba si una orden nueva corresponde a una avería recurrente.",
            ),
            (
                "Ahorro neto estimado", "6 000 SAR",
                "En este ejemplo de un solo periodo y sin IVA, se compran 900 unidades a 110 SAR cada una en lugar de 120 SAR. Al descontar de los 9 000 SAR de ahorro en precio los 3 000 SAR de puesta en marcha facturados aparte, quedan unos 6 000 SAR netos.",
                "Calcula el coste de la cantidad real al precio anterior. Revisa las facturas y el libro mayor con Finanzas para contar el coste inicial una sola vez.",
            ),
            (
                "Inventario duplicado", "8 días",
                "Supón que dos proveedores reservan 800 y 600 unidades y ambos incluyen las mismas 200. A 100 unidades diarias, las 1 200 disponibles duran 12 días y faltan piezas del día 13 al 20 si la reposición se puede usar al inicio del día 21.",
                "Confirma con el almacén los lotes y quién puede autorizar la salida. Identifica el primer turno que podrá utilizar las piezas de repuesto.",
            ),
        ],
    },
    "pt-BR": {
        "label": "Guia prático",
        "title": "Três verificações antes de assinar",
        "intro": "Confira o relatório de manutenção, a economia estimada e as reservas de estoque antes de se comprometer com um fornecedor.",
        "test": "O que conferir",
        "sources": "Os exemplos completos estão disponíveis em inglês e árabe.",
        "cards": [
            (
                "Renovação do contrato de manutenção", "98%",
                "Imagine que 98 das 100 ordens de serviço com vencimento no mês foram encerradas no prazo. Após 30 dias de acompanhamento de cada ordem, 12 tinham sido reabertas e 86 atenderam aos dois critérios.",
                "Compare o número do equipamento e o código da falha com as anotações do técnico. Verifique se uma nova ordem registra a mesma falha.",
            ),
            (
                "Economia líquida estimada", "6.000 SAR",
                "Neste exemplo de um único período, a compra de 900 unidades custou 110 SAR por unidade em vez de 120 SAR, sem IVA. Dos 9.000 SAR de economia no preço, descontam-se 3.000 SAR de implantação cobrados à parte, restando cerca de 6.000 SAR líquidos.",
                "Recalcule o custo da quantidade comprada pelo preço anterior. Confira as faturas e o livro razão com a equipe financeira para contar a implantação uma única vez.",
            ),
            (
                "Estoque contado em duplicidade", "8 dias",
                "Imagine que dois fornecedores reservaram 800 e 600 unidades, mas ambos incluíram as mesmas 200. As 1.200 unidades disponíveis duram 12 dias a um consumo de 100 por dia, deixando os dias 13 a 20 sem cobertura se a reposição puder ser usada no início do dia 21.",
                "Confirme com o almoxarifado os lotes e quem pode autorizar a saída. Identifique o primeiro turno que poderá usar as peças de reposição.",
            ),
        ],
    },
    "hi": {
        "label": "व्यावहारिक गाइड",
        "title": "हस्ताक्षर से पहले तीन जाँचें",
        "intro": "आपूर्तिकर्ता से समझौता करने से पहले रखरखाव की रिपोर्ट, अनुमानित बचत और आरक्षित स्टॉक की जाँच करें।",
        "test": "क्या जाँचें",
        "sources": "पूरे उदाहरण अंग्रेज़ी और अरबी में उपलब्ध हैं।",
        "cards": [
            (
                "रखरखाव अनुबंध का नवीनीकरण", "98%",
                "मान लें कि महीने में पूरे होने वाले 100 कार्य आदेशों में से 98 समय पर बंद हुए। हर बंद आदेश पर 30 दिन नज़र रखने से पता चला कि 12 दोबारा खोले गए और 86 ने दोनों शर्तें पूरी कीं।",
                "उपकरण संख्या और खराबी के कोड का मिलान तकनीशियन के नोट्स से करें। जाँचें कि कहीं पुरानी खराबी के लिए नया टिकट तो नहीं खोला गया।",
            ),
            (
                "अनुमानित शुद्ध बचत", "6,000 SAR",
                "मान लें कि एक ही अवधि में 900 इकाइयाँ 120 के बजाय 110 सऊदी रियाल (SAR) प्रति इकाई की दर से खरीदी गईं, जिसमें वैट शामिल नहीं है। कीमत में कमी से बचे 9,000 SAR में से 3,000 SAR का अलग से लिया गया सेटअप शुल्क घटाने पर अनुमानित शुद्ध बचत 6,000 SAR है।",
                "खरीदी गई वास्तविक मात्रा की लागत पुरानी दर पर निकालें। वित्त टीम के साथ बिल और बहीखाते का मिलान करें ताकि सेटअप शुल्क सिर्फ़ एक बार गिना जाए।",
            ),
            (
                "एक ही स्टॉक की दोहरी गिनती", "8 दिन",
                "मान लें कि दो आपूर्तिकर्ताओं ने 800 और 600 इकाइयाँ आरक्षित कीं, लेकिन दोनों ने वही 200 इकाइयाँ गिन लीं। रोज़ 100 इकाइयों की खपत पर उपलब्ध 1,200 इकाइयाँ 12 दिन चलेंगी और नई खेप 21वें दिन की शुरुआत में उपयोग के लिए तैयार होने पर 13वें से 20वें दिन तक कमी रहेगी।",
                "गोदाम से बैच नंबर और माल जारी करने का अधिकार जाँचें। पता करें कि किस शिफ़्ट से नए पुर्ज़ों का इस्तेमाल हो सकेगा।",
            ),
        ],
    },
    "ja": {
        "label": "実務ガイド",
        "title": "契約前に確認したい3つのこと",
        "intro": "契約を結ぶ前に、保守実績、コスト削減の見積もり、確保した在庫の内訳を確かめましょう。",
        "test": "確認のポイント",
        "sources": "詳しい事例は英語とアラビア語でご覧いただけます。",
        "cards": [
            (
                "保守契約の更新", "98%",
                "今月が期限の作業指示100件のうち、98件が期限内に完了したとします。完了後30日間ずつ追跡すると12件が再開され、期限内に完了して再開されなかったのは86件です。",
                "設備番号と故障コードを技術者の作業記録と照合し、同じ故障が別の受付番号で報告されていないか確認します。",
            ),
            (
                "実質削減額の見込み", "6,000 SAR",
                "ある集計期間に、付加価値税を除く単価120サウジリヤル（SAR）を110 SARに引き下げ、900個購入したとします。値下げによる削減額9,000 SARから別途請求された初期費用3,000 SARを引くと、実質削減額は6,000 SARの見込みです。",
                "実際の購入数量に旧単価を掛けます。経理担当者と一緒に請求書と総勘定元帳を照合し、初期費用の二重計上を防ぎます。",
            ),
            (
                "在庫の二重計上", "8日間",
                "2社がそれぞれ800個と600個を確保し、そのうち200個が重複していたとします。使える1,200個は1日100個の消費で12日分しかないため、補充分を使えるのが21日目の始めなら13日目から20日目まで在庫が不足します。",
                "倉庫担当者にロット番号と出庫の承認権限を確認し、補充した部品を使える最初の勤務シフトを特定します。",
            ),
        ],
    },
}
