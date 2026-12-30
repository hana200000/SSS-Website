"""Primary references for practice. All commercial inputs and worked examples are fictional."""
from html import escape as e
CABINET='https://www.gov.uk/government/publications/the-sourcing-and-consultancy-playbooks/'
REFS={
 'policy':('New Zealand Government Procurement · policy design','المشتريات الحكومية النيوزيلندية · صياغة السياسة','https://www.procurement.govt.nz/guides/how-to-write-a-procurement-policy/'),
 'sa':('Saudi Ministry of Finance · official rules and regulations in Arabic','وزارة المالية السعودية · الأنظمة واللوائح','https://www.mof.gov.sa/ar/new-tenders-procurement-low/rules-regulations'),
 'sourcing':('UK Cabinet Office · sourcing and delivery','مكتب مجلس الوزراء البريطاني · التوريد والتنفيذ',CABINET+'the-sourcing-playbook-html'),
 'finance':('UK Cabinet Office · supplier financial standing','مكتب مجلس الوزراء البريطاني · الملاءة المالية للمورّد',CABINET+'assessing-and-monitoring-the-economic-and-financial-standing-of-suppliers-guidance-note-html--2'),
 'pricing':('UK Cabinet Office · cost drivers and indexation','مكتب مجلس الوزراء البريطاني · محركات التكلفة وربط السعر بالمؤشر',CABINET+'risk-allocation-and-pricing-approaches-guidance-note-html'),
 'gastat':('GASTAT · Saudi wholesale price index methodology','الهيئة العامة للإحصاء · منهجية الرقم القياسي لأسعار الجملة','https://www.stats.gov.sa/en/w/methodology-and-quality-report-of-wholesale-price-index-statistics'),
 'fx':('International Trade Administration · currency risk','إدارة التجارة الدولية الأمريكية · مخاطر العملة','https://www.trade.gov/foreign-exchange-risk'),
 'scor':('ASCM · SCOR process model','جمعية إدارة سلاسل الإمداد · نموذج عمليات سكور','https://scor.ascm.org/processes/introduction'),
 'resilience':('UK government · supply chain resilience','الحكومة البريطانية · مرونة سلاسل الإمداد','https://www.gov.uk/government/publications/supply-chain-resilience/dit-supply-chains-resilience-framework'),
 'trace':('GS1 · Global Traceability Standard','منظمة GS1 · المعيار العالمي للتتبّع','https://ref.gs1.org/standards/global-traceability/'),
 'labour':('OECD · responsible business conduct and due diligence','منظمة التعاون الاقتصادي والتنمية · العناية الواجبة والسلوك المسؤول','https://www.oecd.org/en/publications/oecd-due-diligence-guidance-for-responsible-business-conduct_15f5f4b3-en.html'),
 'improve':('ASQ · eight disciplines for corrective action','الجمعية الأمريكية للجودة · المنهجية الثمانية للإجراء التصحيحي','https://asq.org/quality-resources/eight-disciplines-8d'),
 'data':('UK government · data quality dimensions','الحكومة البريطانية · أبعاد جودة البيانات','https://www.gov.uk/government/publications/the-government-data-quality-framework/the-government-data-quality-framework'),
 'open':('UK government · open standards and interoperability','الحكومة البريطانية · المعايير المفتوحة والتوافق بين الأنظمة','https://www.gov.uk/guidance/make-use-of-open-standards'),
 'nca':('Saudi National Cybersecurity Authority · essential controls (PDF)','الهيئة الوطنية للأمن السيبراني · الضوابط الأساسية (PDF)','https://cdn.nca.gov.sa/api/files/public/upload/86e09090-44e4-481f-bc28-355673607654_ECC--2024-EN.pdf'),
 'cyber':('NIST · cybersecurity in the supply chain','المعهد الأمريكي للمعايير والتقنية · الأمن السيبراني في سلسلة الإمداد','https://csrc.nist.gov/pubs/sp/800/161/r1/upd1/final'),
 'identity':('NIST · identity and authority for AI agents','المعهد الأمريكي للمعايير والتقنية · هوية الوكيل وصلاحياته','https://www.nist.gov/blogs/cybersecurity-insights/back-future-why-agentic-ai-needs-strong-identity-foundation'),
 'ai':('NIST · generative AI risk profile (PDF)','المعهد الأمريكي للمعايير والتقنية · مخاطر الذكاء الاصطناعي التوليدي (PDF)','https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf'),
 'agent':('OWASP · limiting excessive AI privileges','مشروع OWASP · الحد من الصلاحيات المفرطة للذكاء الاصطناعي','https://genai.owasp.org/llmrisk/llm062025-excessive-agency/'),
 'fraud':('FBI · independent payment checks','مكتب التحقيقات الفيدرالي · التحقق المستقل من طلبات الدفع','https://www.fbi.gov/how-we-can-help-you/common-frauds-and-scams/business-email-compromise'),
 'retry':('AWS · preventing duplicate actions on retry','خدمات أمازون السحابية · منع تكرار الإجراء عند إعادة المحاولة','https://docs.aws.amazon.com/wellarchitected/latest/framework/rel04-bp04.html'),
 'contract':('World Bank · contract management guidance (PDF)','البنك الدولي · دليل إدارة العقود (PDF)','https://thedocs.worldbank.org/en/doc/91fb360c22051e5c09809215cb32f117-0290012024/original/Contract-Management-Practice-Procurement-Guidance-June-2024.pdf'),
 'record':('Open Contracting Partnership · contracting data','شراكة التعاقد المفتوح · بيانات التعاقد','https://standard.open-contracting.org/latest/en/primer/how/'),
}
def reference(k,ar):
 url=REFS[k][2]
 return url.replace('/en/w/','/ar/w/') if ar and k=='gastat' else url
def citations(keys,ar):
 return ''.join(f'<a rel="external" href="{e(reference(k,ar))}">{e(REFS[k][ar])}</a>' for k in keys)
def ref_urls(keys,ar=False):return [reference(k,ar) for k in dict.fromkeys(keys)]
