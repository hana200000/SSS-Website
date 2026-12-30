"""Bilingual editorial comparisons. The scenarios are illustrations, not product test results."""

_REFERENCES = {
    'zip': 'https://zip.com/products/intake-to-procure',
    'joule': 'https://www.sap.com/use-cases/joule-assistant/sourcing-assistant',
    'ivalua': 'https://www.ivalua.com/solutions/process/strategic-sourcing/sourcing/',
    'extract': 'https://www.sirion.ai/platform/store/contract-data-extraction/',
    'rossum': 'https://docs.coupa.com/en/product-documentation/rossum/welcome-to-rossum-knowledge-base/integrations/coupa/supplier-statement-reconciliation',
    'cloud': 'https://www.sap.com/products/erp/s4hana/features/procurement.html',
    'oracle': 'https://www.oracle.com/erp/procurement/',
    'ms': 'https://learn.microsoft.com/en-us/dynamics365/supply-chain/procurement/vendor-collaboration-work-external-vendors',
    'odoo': 'https://www.odoo.com/documentation/19.0/applications/inventory_and_mrp/purchase/manage_deals/manage.html',
    'penny': 'https://penny.co/platform/strategic-sourcing/',
    'ariba': 'https://www.sap.com/products/spend-management/ariba-sourcing/features.html',
    'performance': 'https://www.sirion.ai/platform/manage/contract-performance-management/',
}

ARTICLES = {
    'ai-procurement-tools': {
        'en': {
            'title': 'Best AI tools for procurement by task',
            'description': 'Compare Zip, SAP Ariba, Ivalua, Sirion and Coupa with Rossum. Use five practical tests to choose an AI tool for your procurement team.',
            'answer': 'Where does your team lose the most time? For incomplete purchase requests, start with Zip. For preparing a tender, try SAP Ariba. For splitting an award between suppliers, test Ivalua. Sirion addresses contract review, while teams already using Coupa can evaluate Rossum for invoice work.',
            'method': 'This shortlist uses vendor documentation to match each tool to one task. The demonstrations below are proposed buying tests. Confirm the exact module, language support and data access in your own environment before scoring results.',
            'columns': ['AI tool', 'Where to try it', 'What to ask the vendor to demonstrate'],
            'rows': [
                ('zip', 'Zip Intake-to-Procure', 'Staff submit free-text requests that buyers repeatedly send back for details.', 'Submit a software request without a cost centre. Check which field is flagged and who receives the corrected request.', _REFERENCES['zip']),
                ('sap', 'SAP Ariba Sourcing Assistant', 'Category managers rebuild similar sourcing events each year.', 'Draft a new event from last year’s tender. Change the delivery date and check whether the old date survives in any attachment.', _REFERENCES['joule']),
                ('ivalua', 'Ivalua eSourcing', 'Allocation depends on supplier capacity as well as price.', 'Split 1,000 units between two qualified suppliers. Cap the cheaper one at 600 and ask for the cost of the remaining 400.', _REFERENCES['ivalua']),
                ('sirion', 'Sirion', 'Reviewers need to locate obligations across long agreements.', 'Give it a contract and a later amendment. Ask for the current notice period and the exact clause that changed it.', _REFERENCES['extract']),
                ('coupa', 'Coupa + Rossum', 'Your team checks supplier statements by hand. Ask for a demonstration of Rossum’s statement reconciliation with Coupa, using fictitious invoices.', 'Include a paid invoice, a disputed invoice and an unknown reference. Check whether the reviewer can trace each status to a record.', _REFERENCES['rossum']),
            ],
            'case_title': 'How much time did AI really save?',
            'case': 'Suppose buyers handle 40 requests in 18 minutes each on average. With AI, each takes 8 minutes plus 3 minutes of human review. That frees 280 minutes across the batch, or 4 hours and 40 minutes. Any extra time correcting misrouted requests still comes off that figure.',
            'steps': [
                'Prepare anonymised requests in Arabic and English. Include missing fields and two similar supplier names. Agree on the expected action for each request.',
                'Run the same set through both workflows. Record minutes including corrections, requests sent to the right person on the first attempt and any approval the tool skipped.',
                'Treat a skipped mandatory approval as a failed control. Resolve it before comparing time saved or the cost of a wider rollout.',
            ],
            'faq': [
                ('Can one AI tool handle every procurement task?', 'Some suites cover several steps. Ask for one request to be traced all the way to the invoice, with every handoff and separately licensed component identified.'),
                ('How do you test Arabic procurement documents?', 'Use a bilingual quote with two units of measure and freight on a separate line. Have a buyer verify quantities, currency, freight and the original wording behind each extracted amount.'),
            ],
        },
        'ar': {
            'title': 'أفضل أدوات الذكاء الاصطناعي للمشتريات حسب المهمة',
            'description': 'قارن بين Zip وSAP Ariba وIvalua وSirion وتكامل Coupa مع Rossum عبر خمسة اختبارات عملية، واحسب الوقت الذي يوفّره فريق المشتريات بعد المراجعة.',
            'answer': 'أين يضيع وقت فريقك؟ إذا كانت طلبات الشراء تعود إلى أصحابها لنقص البيانات، فابدأ بتجربة Zip. ولإعداد المنافسات جرّب SAP Ariba، ولتوزيع الترسية بين المورّدين اختبر Ivalua. أمّا لمراجعة العقود فادرس Sirion، ولمطابقة كشوف حسابات المورّدين في Coupa فقيّم تكامله مع Rossum.',
            'method': 'استند اختيار الأدوات إلى وثائق الشركات المطوّرة. والاختبارات أدناه مقترحات لتقييم كل أداة قبل الشراء. تحقّق من الوحدة المشمولة في العرض، ودعم اللغة العربية وصلاحيات الوصول إلى البيانات في بيئة منشأتك.',
            'columns': ['الأداة', 'متى تفيدك؟', 'ماذا تطلب في العرض التجريبي؟'],
            'rows': [
                ('zip', 'Zip Intake-to-Procure', 'يرسل الموظفون طلبات بنصّ حر ويعيدها فريق المشتريات مرارًا لاستكمال البيانات.', 'أرسل طلب شراء برنامج من دون تحديد مركز التكلفة. تحقّق من الحقل الذي تنبّهت إليه الأداة وإلى من أحالت الطلب بعد استكماله.', _REFERENCES['zip']),
                ('sap', 'SAP Ariba Sourcing Assistant', 'يعيد مسؤولو الفئات إعداد منافسات متشابهة كل عام.', 'اطلب مسودة مبنية على منافسة العام الماضي. غيّر موعد التسليم ثم راجع المرفقات بحثًا عن أي تاريخ قديم.', _REFERENCES['joule']),
                ('ivalua', 'Ivalua eSourcing', 'تؤثر قدرة المورّد على التوريد في توزيع الترسية إلى جانب السعر.', 'وزّع ١٬٠٠٠ وحدة بين مورّدين مؤهّلين. حدّد سقف المورّد الأقل سعرًا عند ٦٠٠ وحدة، واطلب تكلفة الوحدات الـ٤٠٠ المتبقية.', _REFERENCES['ivalua']),
                ('sirion', 'Sirion', 'يستغرق تحديد التزامات الأطراف في العقود الطويلة وقتًا كبيرًا.', 'قدّم عقدًا وملحقًا لاحقًا عدّل مهلة الإشعار. اطلب المهلة السارية ونص البند الذي عدّلها.', _REFERENCES['extract']),
                ('coupa', 'Coupa + Rossum', 'يراجع فريق الحسابات الدائنة كشوف المورّدين يدويًا. اطلب تجربة مطابقة الكشوف عبر Rossum وCoupa بفواتير افتراضية.', 'أدرج فاتورة مسدّدة وأخرى محل اعتراض ورقم فاتورة غير مسجّل. تحقّق من قدرة المراجع على تتبّع سبب تصنيف كل حالة.', _REFERENCES['rossum']),
            ],
            'case_title': 'كم من الوقت وفّر الذكاء الاصطناعي فعليًا؟',
            'case': 'لنفترض أن الفريق يعالج ٤٠ طلبًا بمتوسط ١٨ دقيقة للطلب. بعد استخدام الأداة استغرق الطلب ٨ دقائق، ثم احتاج إلى ٣ دقائق للمراجعة البشرية. وفّر الفريق ٢٨٠ دقيقة، أي ٤ ساعات و٤٠ دقيقة. اخصم منها أي وقت إضافي لتصحيح الطلبات التي أُحيلت إلى جهة خاطئة.',
            'steps': [
                'جهّز طلبات بالعربية والإنجليزية بعد إزالة البيانات التي تكشف هوية أصحابها. ضمّن حقولًا ناقصة واسمَي مورّدين متشابهين، وحدّد مسبقًا الإجراء الصحيح لكل طلب.',
                'اختبر الطلبات نفسها بالطريقتين. سجّل زمن المعالجة والتصحيح، وعدد الطلبات التي أُحيلت إلى الجهة الصحيحة من أول مرة، وأي موافقة تجاوزتها الأداة.',
                'إذا تجاوزت الأداة موافقة إلزامية، فتوقّف وعالج الخلل قبل المفاضلة على أساس الوقت المتاح للفريق أو تكلفة التوسّع في الاستخدام.',
            ],
            'faq': [
                ('هل تكفي أداة واحدة لجميع مهام المشتريات؟', 'تغطي بعض الأنظمة عدة مراحل. اطلب تتبّع طلب شراء واحد حتى صدور الفاتورة، مع تحديد كل نقطة انتقال بين الأنظمة والوحدات التي تتطلّب ترخيصًا إضافيًا.'),
                ('كيف أختبر دقّة الأداة في قراءة عروض الأسعار بالعربية؟', 'استخدم عرضًا باللغتين فيه وحدتا قياس مختلفتان وتكلفة شحن في بند مستقل. اطلب من المختص مراجعة الكميات والعملة والشحن ومطابقة كل مبلغ بالنص الأصلي.'),
            ],
        },
    },
    'procurement-erp-systems': {
        'en': {
            'title': 'Best ERP systems for procurement compared',
            'description': 'Compare purchasing in SAP Cloud ERP, Oracle Fusion, Microsoft Dynamics 365 and Odoo. Test each system with the same partial receipt and disputed invoice.',
            'answer': 'For purchase approvals across teams, start with SAP Cloud ERP. If supplier qualification is the main constraint, examine Oracle Fusion. For order changes initiated by suppliers, look at Microsoft Dynamics 365. For a focused test of receiving and bill control, try Odoo Purchase.',
            'method': 'These are procurement workflows inside broader enterprise resource planning (ERP) systems. The comparison uses each vendor’s published scope. Use the same purchase order, user roles and exceptions in every demo, then compare the work needed to support them.',
            'columns': ['System or module', 'A useful starting point', 'Exception to test'],
            'rows': [
                ('sap', 'SAP Cloud ERP', 'Purchasing teams need clear responsibility for requisition and purchase order approvals.', 'Raise an approved order above a manager’s limit. Show who must approve the change before the order goes to the supplier.', _REFERENCES['cloud']),
                ('oracle', 'Oracle Fusion Cloud Procurement', 'Purchasing decisions depend on supplier registration and qualification records.', 'Let a required supplier certificate expire between the award and the next order. Show what the buyer sees and who can clear the exception.', _REFERENCES['oracle']),
                ('microsoft', 'Microsoft Dynamics 365 Supply Chain Management', 'Suppliers need a way to confirm purchase orders or propose changes without electronic data interchange.', 'Have a supplier propose a later delivery date. Compare the two versions and identify who accepted the delay.', _REFERENCES['ms']),
                ('odoo', 'Odoo Purchase', 'The team needs to control billing by ordered or received quantity. Odoo 19 documents three-way matching for receipt-based billing.', 'Receive only part of an order and enter a bill for the full quantity. Check whether a warning, a payment block or a manual review follows.', _REFERENCES['odoo']),
            ],
            'case_title': 'The 100-unit order that exposes weak invoice controls',
            'case': 'Order 100 units at SAR 680 each, excluding VAT. The warehouse accepts 92. The supplier invoices SAR 68,000. At the agreed rate, accepted goods account for SAR 62,560 and the unmatched eight units for SAR 5,440. Ask the presenter to trace that difference from receipt to payment review.',
            'steps': [
                'Give the buyer, warehouse clerk and accounts payable reviewer separate accounts. Record which actions each person can perform.',
                'Compare the purchase order, goods receipt and invoice. Record who can release the discrepancy, what evidence they need and whether a reason appears in the audit history.',
                'Receive the final eight units and replay the invoice. Check for duplicate liability. List every extra module, integration, configuration step and manual workaround the demonstration required.',
            ],
            'faq': [
                ('Should we replace our ERP to improve procurement?', 'Start by testing the existing system. If receipts and payments reconcile but bid evaluation still runs in spreadsheets, compare a sourcing add-on with a full replacement. Include integration and migration effort.'),
                ('How can we compare three-year ownership costs?', 'Use identical user counts, companies and transaction volumes. Add implementation, migration, integration and training to 36 months of subscriptions and support. Separate any tax, currency and renewal assumptions.'),
            ],
        },
        'ar': {
            'title': 'مقارنة أفضل أنظمة تخطيط موارد المنشأة للمشتريات',
            'description': 'قارن المشتريات في SAP وOracle وMicrosoft Dynamics 365 وOdoo. اختبر صلاحيات الاعتماد ومطابقة الفاتورة بأمر الشراء عند استلام جزء من الكمية.',
            'answer': 'إذا كانت الأولوية لتنظيم اعتمادات الشراء بين الإدارات، فابدأ بتقييم SAP Cloud ERP. ولتأهيل المورّدين ادرس Oracle Fusion. وإذا كان المورّدون يقترحون تعديلات متكررة على أوامر الشراء، فاختبر Microsoft Dynamics 365. ولضبط الفوترة حسب الكمية المستلمة، جرّب Odoo Purchase.',
            'method': 'تركّز المقارنة على مهام المشتريات ضمن أنظمة تخطيط موارد المنشأة (ERP)، وتستند إلى النطاق المنشور لكل نظام. استخدم أمر الشراء نفسه والأدوار والحالات الاستثنائية ذاتها في جميع العروض، ثم قارن الجهد اللازم لتطبيقها.',
            'columns': ['النظام أو الوحدة', 'متى تبدأ بتقييمه؟', 'حالة استثنائية للاختبار'],
            'rows': [
                ('sap', 'SAP Cloud ERP', 'عندما تحتاج الإدارات إلى تحديد المسؤول عن اعتماد طلبات الشراء وأوامر الشراء.', 'ارفع قيمة أمر معتمد لتتجاوز صلاحية المدير المالية. من يعتمد التعديل قبل إرسال الأمر إلى المورّد؟', _REFERENCES['cloud']),
                ('oracle', 'Oracle Fusion Cloud Procurement', 'عندما يعتمد قرار الشراء على سجلّ المورّد ونتائج تأهيله.', 'افترض أن شهادة إلزامية للمورّد انتهت بعد الترسية وقبل إصدار الأمر التالي. ما الذي يظهر للمشتري ومن يملك صلاحية معالجة الحالة؟', _REFERENCES['oracle']),
                ('microsoft', 'Microsoft Dynamics 365 Supply Chain Management', 'عندما يحتاج المورّد إلى تأكيد أمر الشراء أو اقتراح تعديله من دون ربط إلكتروني مباشر بين النظامين.', 'اطلب من المورّد اقتراح تأجيل التسليم. قارن النسختين وتحقّق من هوية من وافق على التأجيل.', _REFERENCES['ms']),
                ('odoo', 'Odoo Purchase', 'عندما تريد ضبط الفوترة حسب الكمية المطلوبة أو المستلمة. يربط دليل الإصدار ١٩ المطابقة الثلاثية بالفوترة حسب الكمية المستلمة.', 'سجّل استلام جزء من الكمية وأدخل فاتورة بكاملها. هل يكتفي النظام بالتنبيه، أم يوقف السداد، أم يحيل الفاتورة إلى المراجعة؟', _REFERENCES['odoo']),
            ],
            'case_title': 'أمر شراء من ١٠٠ وحدة يكشف دقة ضوابط الفوترة',
            'case': 'طلبت المنشأة ١٠٠ وحدة بسعر ٦٨٠ ريالًا للوحدة قبل ضريبة القيمة المضافة. قَبِل المستودع ٩٢ وحدة، وأصدر المورّد فاتورة بمبلغ ٦٨٬٠٠٠ ريال. تبلغ قيمة الكمية المقبولة ٦٢٬٥٦٠ ريالًا، ويتبقى فرق قدره ٥٬٤٤٠ ريالًا مقابل ٨ وحدات. اطلب تتبّع هذا الفرق من محضر الاستلام حتى مراجعة الدفعة.',
            'steps': [
                'خصّص حسابًا مستقلًا لكل من المشتري وأمين المستودع ومراجع الحسابات الدائنة. سجّل الصلاحيات المتاحة لكل منهم.',
                'طابق أمر الشراء ومحضر الاستلام والفاتورة. تحقّق ممّن يملك صلاحية اعتماد الصرف عند وجود فرق، وما المستندات المطلوبة، وهل يظهر سبب الاعتماد في سجل المراجعة.',
                'سجّل استلام الوحدات الثماني المتبقية ثم أعد إدخال الفاتورة لاختبار منع تكرار المبلغ المستحق. احصر ما تطلّبه العرض من وحدات إضافية وربط وتهيئة وتدخّل يدوي.',
            ],
            'faq': [
                ('هل نحتاج إلى استبدال النظام الحالي لتحسين المشتريات؟', 'اختبر النظام الحالي أولًا. إذا كانت المطابقة والسداد يعملان بكفاءة لكن الفريق يقيّم العروض في جداول منفصلة، فقارن تكلفة إضافة أداة للمنافسات بتكلفة الاستبدال الكامل، مع احتساب الربط وترحيل البيانات.'),
                ('كيف نقارن التكلفة الكلية للملكية على مدى ثلاث سنوات؟', 'وحّد عدد المستخدمين والشركات وحجم المعاملات. اجمع تكاليف التنفيذ والترحيل والربط والتدريب مع رسوم الاشتراك والدعم لمدة ٣٦ شهرًا. وضّح افتراضات الضريبة وسعر الصرف والتجديد لكل عرض.'),
            ],
        },
    },
    'penny-sirion-sap': {
        'en': {
            'title': 'Penny vs Sirion vs SAP Ariba for procurement',
            'description': 'Choose between sourcing and contract management. Compare Penny AI, Sirion and SAP Ariba Sourcing using one service tender, a missed target and a potential credit.',
            'answer': 'Start with Penny AI and SAP Ariba Sourcing when buyers struggle to compare bids before award. Start with Sirion when a signed agreement contains commitments that operations and finance struggle to enforce. If both problems exist, ask who carries each awarded term into the live contract.',
            'method': 'The products overlap. This guide covers selected capabilities in the linked documentation. A full suite comparison would require a separate assessment. The same facilities contract gives the sourcing team, service owner and finance reviewer a common way to test the handoff.',
            'columns': ['Product', 'Decision it can support', 'Evidence to request'],
            'rows': [
                ('penny', 'Penny AI Strategic Sourcing', 'Which quotation offers the better commercial terms once buyers account for exclusions?', 'Give two suppliers the same scope. One includes emergency call-outs and one charges separately. Show both original quotes and the adjustment used in the comparison.', _REFERENCES['penny']),
                ('sirion', 'Sirion Contract Performance Management', 'Did the provider meet a signed service level, and what adjustment may apply?', 'Link the service clause to a monthly report. Show the proposed credit, its owner and the evidence finance needs to reconcile the invoice.', _REFERENCES['performance']),
                ('sap', 'SAP Ariba Sourcing', 'How should a team invite suppliers, receive revised bids and record an award decision?', 'Run a second round with a changed response-time target. Show which suppliers received the change and which bid version supported the award.', _REFERENCES['ariba']),
            ],
            'case_title': 'Follow a two-hour promise from tender to invoice',
            'case': 'Imagine a maintenance contract worth SAR 80,000 per month before VAT. It requires a two-hour response for at least 95% of priority calls. Its terms allow a 2% monthly service credit if performance falls below that threshold. Only 36 of 40 eligible calls met the target. At 90%, the potential credit is SAR 1,600. Check exclusions, notice requirements and approval before adjusting the invoice.',
            'steps': [
                'Before award, ask every bidder to define when the response clock starts and stops. Distinguish acknowledgement from arrival on site.',
                'At signature, trace the winning promise into the executed clause. Assign an owner, the source of the call log and the deadline for raising a credit.',
                'At month-end, reconcile the 40 calls to the agreed definition. Ask the service owner to approve disputed cases and finance to record the final adjustment against the invoice.',
            ],
            'faq': [
                ('Does a sourcing module replace contract lifecycle management?', 'Check what happens after signature. If the team still tracks amendments, obligations and missed deadlines by hand, test those gaps before deciding whether another module is worth buying.'),
                ('How can two systems share one contract?', 'Choose an authoritative record for each item. Pass the award ID, contract ID, effective version, service level and owner between systems. Amend the target once and verify that the next performance report uses the correct version.'),
            ],
        },
        'ar': {
            'title': 'مقارنة Penny وSirion وSAP Ariba للمشتريات',
            'description': 'هل تحتاج إلى إدارة المنافسات أم متابعة العقود؟ قارن بين ثلاثة حلول على مثال عقد صيانة، من تقييم عروض المورّدين حتى التحقّق من الخصم المستحق.',
            'answer': 'إذا كانت الصعوبة في مقارنة العروض قبل الترسية، فابدأ بتقييم Penny AI وSAP Ariba Sourcing. وإذا تعذّر على فريقي التشغيل والمالية التحقّق من التزامات المورّد بعد التوقيع، فاختبر Sirion. وعند اجتماع المشكلتين، حدّد من يتولّى نقل كل شرط من العرض الفائز إلى العقد ومتابعة تنفيذه.',
            'method': 'تتداخل بعض وظائف هذه المنتجات. تقتصر المقارنة على قدرات محدّدة وردت في وثائق كل منتج. ويمرّ مثال عقد صيانة المرافق نفسه على فريق المنافسات ومسؤول الخدمة والمراجع المالي لاختبار انتقال المسؤولية بينهم.',
            'columns': ['المنتج', 'القرار الذي يدعمه', 'ما الدليل المطلوب؟'],
            'rows': [
                ('penny', 'Penny AI Strategic Sourcing', 'أيّ العرضين أفضل تجاريًا بعد احتساب البنود المستثناة من السعر؟', 'قدّم نطاق العمل نفسه لمورّدين. يضمّن أحدهما زيارات الطوارئ في السعر ويحاسب الآخر عليها منفصلة. اطلب إظهار العرضين الأصليين وكيفية توحيد أساس المقارنة.', _REFERENCES['penny']),
                ('sirion', 'Sirion Contract Performance Management', 'هل حقّق مقدّم الخدمة المستوى المتفق عليه في العقد، وما الخصم المحتمل؟', 'اربط بند مستوى الخدمة بالتقرير الشهري. اطلب إظهار قيمة الخصم المقترح والمسؤول عن متابعته والمستندات التي تحتاجها المالية لمراجعة الفاتورة.', _REFERENCES['performance']),
                ('sap', 'SAP Ariba Sourcing', 'كيف يدعو الفريق المورّدين ويتلقّى عروضهم المعدّلة ويوثّق قرار الترسية؟', 'ابدأ جولة ثانية بعد تعديل مهلة الاستجابة. تحقّق من المورّدين الذين وصلهم التعديل ومن نسخة العرض التي استند إليها قرار الترسية.', _REFERENCES['ariba']),
            ],
            'case_title': 'تتبّع شرط الاستجابة خلال ساعتين من المنافسة إلى الفاتورة',
            'case': 'لنفترض أن قيمة عقد الصيانة ٨٠٬٠٠٠ ريال شهريًا قبل ضريبة القيمة المضافة. يشترط العقد الاستجابة خلال ساعتين لما لا يقل عن ٩٥٪ من البلاغات ذات الأولوية، ويتيح خصم ٢٪ من المقابل الشهري عند انخفاض الأداء عن هذا الحد. استجاب المورّد في المهلة لـ٣٦ بلاغًا من أصل ٤٠ بلاغًا مشمولًا بالقياس. بلغت النسبة ٩٠٪ والخصم المحتمل ١٬٦٠٠ ريال. راجع الاستثناءات ومهلة الإشعار وصلاحية الاعتماد قبل تعديل الفاتورة.',
            'steps': [
                'قبل الترسية، اطلب من كل متنافس تحديد بداية احتساب زمن الاستجابة ونهايته. هل يكفي تأكيد استلام البلاغ أم يُشترط وصول الفني إلى الموقع؟',
                'عند التوقيع، طابق تعهّد المورّد الفائز مع نص العقد النهائي. حدّد مسؤول المتابعة ومصدر سجلّ البلاغات وآخر موعد للمطالبة بالخصم.',
                'في نهاية الشهر، راجع البلاغات الأربعين وفق التعريف المتفق عليه. اطلب من مسؤول الخدمة البتّ في الحالات المختلف عليها، ومن الإدارة المالية إثبات التسوية النهائية على الفاتورة.',
            ],
            'faq': [
                ('هل تغني وحدة المنافسات عن نظام إدارة دورة حياة العقود؟', 'راجع ما يحدث بعد التوقيع. إذا استمر الفريق في متابعة الملاحق والالتزامات والمواعيد الفائتة يدويًا، فاختبر قدرة النظام على معالجة هذه الفجوات قبل شراء وحدة إضافية.'),
                ('كيف يتعامل نظامان مع عقد واحد؟', 'حدّد المرجع المعتمد لكل بيان. اربط معرّف الترسية برقم العقد وانقل النسخة السارية ومستوى الخدمة واسم المسؤول بين النظامين. عدّل المستوى المستهدف مرة واحدة ثم تحقّق من أن تقرير الأداء التالي يستند إلى النسخة الصحيحة.'),
            ],
        },
    },
}
