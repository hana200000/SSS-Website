"""The original English and Arabic films have local text equivalents on each profile.
Cues double as a short translation alongside the English film on other editions."""
from typing import NamedTuple


class Copy(NamedTuple):
    watch: str
    label: str
    title: str
    brief: str
    try_it: str
    text: str
    open_file: str
    unavailable: str
    cues: tuple


CASES = {
    "en": Copy(
        "Watch the case", "Supply risk · Silent film",
        "When is a second supplier worth it?",
        "A pump seal costs SAR 20. In this example, an hour of lost production costs SAR 30,000. How quickly could a backup supplier get the line running again?",
        "Try the downtime example", "Read the film transcript", "Open MP4",
        "The film could not play here. Read the transcript or open the MP4.",
        (
            "At a port, Abdulmajeed Al Sheraim asks what a SAR 20 pump seal could really cost.",
            "A clock advances two hours. At SAR 30,000 per hour, the estimated cost of stopping the line is SAR 60,000. These figures are illustrative.",
            "A blocked supply route gives way to a second route. Could a backup supplier deliver in time? Check stock, capacity and delivery time.",
            "The film closes on Abdulmajeed Al Sheraim, procurement and strategic sourcing, at ss-sphere.com.",
        ),
    ),
    "ar": Copy(
        "شاهد المثال", "مخاطر التوريد · فيلم صامت",
        "متى نحتاج إلى مورّد بديل؟",
        "سعر حلقة إحكام المضخة 20 ريالًا. في هذا المثال، تكلّف ساعة توقّف الإنتاج 30 ألف ريال. هل يستطيع المورّد البديل إيصال القطعة قبل أن يتوقّف الخط؟",
        "جرّب حساب تكلفة التوقّف", "اقرأ نص الفيلم", "فتح ملف MP4",
        "تعذّر تشغيل الفيلم هنا. يمكنك قراءة النص أو فتح ملف MP4.",
        (
            "يظهر عبدالمجيد آل شريم أمام ميناء ويطرح سؤالًا عن التكلفة الفعلية لحلقة إحكام مضخة ثمنها 20 ريالًا.",
            "تتقدّم الساعة ساعتين. إذا توقّف خط الإنتاج بتكلفة 30 ألف ريال للساعة، فقد تبلغ تكلفة التوقّف 60 ألف ريال. الأرقام افتراضية.",
            "يظهر مسار توريد بديل عند تعطّل المسار الأول. هل يستطيع المورّد البديل التسليم في الوقت المناسب؟ تحقّق من المخزون والطاقة الإنتاجية ومدة التوريد.",
            "يُختتم الفيلم باسم عبدالمجيد آل شريم وتخصّصه في المشتريات والتوريد الاستراتيجي وعنوان الموقع ss-sphere.com.",
        ),
    ),
    "de": Copy(
        "Film ansehen", "Lieferrisiko · Stummfilm auf Englisch",
        "Wann lohnt sich ein zweiter Lieferant?",
        "Eine Pumpendichtung kostet 20 SAR. Eine Stunde Produktionsstillstand kostet in diesem Beispiel 30.000 SAR. Kann ein Ersatzlieferant das Teil rechtzeitig liefern?",
        "Stillstandskosten berechnen (EN)", "Deutschen Filmtext lesen", "MP4 öffnen",
        "Das Video kann hier nicht abgespielt werden. Öffnen Sie die MP4-Datei oder lesen Sie den Filmtext.",
        (
            "Am Hafen fragt Abdulmajeed Al Sheraim, was eine Pumpendichtung für 20 SAR wirklich kosten kann.",
            "Die Uhr rückt zwei Stunden vor. Bei 30.000 SAR pro Stunde kostet der Stillstand in diesem Beispiel 60.000 SAR.",
            "Eine Lieferroute fällt aus. Kann die Alternative rechtzeitig liefern? Bestand, Kapazität und Lieferzeit prüfen.",
            "Abdulmajeed Al Sheraim, Einkauf und strategische Beschaffung. ss-sphere.com",
        ),
    ),
    "zh-Hans": Copy(
        "观看短片", "供应风险 · 英文无声短片",
        "什么时候值得引入第二家供应商？",
        "一个泵密封圈只要 20 沙特里亚尔。在这个示例中，生产线每停工一小时就会损失 30,000 沙特里亚尔。备用供应商能及时交货吗？",
        "试算停工成本（英文）", "阅读中文解说", "打开 MP4",
        "此处无法播放视频。请阅读解说或打开 MP4 文件。",
        (
            "在港口，Abdulmajeed Al Sheraim 提出一个问题。一个售价 20 沙特里亚尔的泵密封圈，实际代价可能有多高？",
            "时钟走过两小时。按每小时 30,000 沙特里亚尔计算，本例的停工成本为 60,000 沙特里亚尔。",
            "一条供应路线中断，另一条路线出现。备用供应商能及时交货吗？请核实库存、产能和交货时间。",
            "片尾显示 Abdulmajeed Al Sheraim 的姓名、采购与战略寻源专业领域和网址 ss-sphere.com。",
        ),
    ),
    "es": Copy(
        "Ver el caso", "Riesgo de suministro · Vídeo sin sonido en inglés",
        "¿Cuándo conviene contar con un segundo proveedor?",
        "Una junta de bomba cuesta 20 SAR. En este ejemplo, detener la producción cuesta 30.000 SAR por hora. ¿Llegaría el repuesto a tiempo?",
        "Calcular el coste de la parada (EN)", "Leer la versión en español", "Abrir MP4",
        "No se puede reproducir el vídeo aquí. Puede leer el texto o abrir el MP4.",
        (
            "En un puerto, Abdulmajeed Al Sheraim pregunta cuánto puede costar en realidad una junta de bomba de 20 SAR.",
            "El reloj avanza dos horas. A 30.000 SAR por hora, la parada costaría 60.000 SAR en este ejemplo.",
            "Una ruta se bloquea y aparece otra. ¿Puede el proveedor alternativo entregar a tiempo? Compruebe existencias, capacidad y plazo de entrega.",
            "Abdulmajeed Al Sheraim, compras y abastecimiento estratégico. ss-sphere.com",
        ),
    ),
    "fr": Copy(
        "Voir le film", "Risque fournisseur · Film muet en anglais",
        "Quand faut-il un deuxième fournisseur ?",
        "Un joint de pompe coûte 20 SAR. Dans cet exemple, une heure d’arrêt de production coûte 30 000 SAR. Le fournisseur de secours peut-il livrer la pièce à temps ?",
        "Simuler le coût d’un arrêt (EN)", "Lire le texte en français", "Ouvrir le MP4",
        "La lecture a échoué. Vous pouvez lire le texte ou ouvrir le fichier MP4.",
        (
            "Dans un port, Abdulmajeed Al Sheraim s’interroge sur le coût réel d’un joint de pompe à 20 SAR.",
            "L’horloge avance de deux heures. À 30 000 SAR par heure, le coût de l’arrêt atteint 60 000 SAR dans cet exemple.",
            "Un trajet est bloqué, un autre apparaît. Le fournisseur de secours peut-il livrer à temps ? Vérifiez le stock, la capacité et le délai de livraison.",
            "Abdulmajeed Al Sheraim, achats et approvisionnement stratégique. ss-sphere.com",
        ),
    ),
    "pt-BR": Copy(
        "Assistir ao vídeo", "Risco de fornecimento · Vídeo sem áudio em inglês",
        "Quando vale a pena ter um segundo fornecedor?",
        "Uma vedação de bomba custa 20 SAR. Neste exemplo, cada hora de produção parada custa 30.000 SAR. O fornecedor alternativo entregaria a peça a tempo?",
        "Simular o custo da parada (EN)", "Ler o texto em português", "Abrir MP4",
        "Não foi possível reproduzir o vídeo aqui. Leia o texto ou abra o arquivo MP4.",
        (
            "Em um porto, Abdulmajeed Al Sheraim pergunta qual pode ser o custo real de uma vedação de bomba de 20 SAR.",
            "O relógio avança duas horas. A 30.000 SAR por hora, a parada custaria 60.000 SAR neste exemplo.",
            "Uma rota é bloqueada e outra aparece. O fornecedor alternativo entregaria a tempo? Confira o estoque, a capacidade e o prazo de entrega.",
            "Abdulmajeed Al Sheraim, compras e suprimentos estratégicos. ss-sphere.com",
        ),
    ),
    "hi": Copy(
        "फ़िल्म देखें", "आपूर्ति का जोखिम · अंग्रेज़ी में मूक फ़िल्म",
        "दूसरा आपूर्तिकर्ता कब फ़ायदेमंद है?",
        "पंप की एक सील की कीमत 20 सऊदी रियाल है। इस उदाहरण में एक घंटे के लिए उत्पादन रुकने की लागत 30,000 रियाल है। क्या दूसरा आपूर्तिकर्ता समय पर सील पहुँचा सकता है?",
        "उत्पादन रुकने की लागत आँकें (EN)", "हिंदी में विवरण पढ़ें", "MP4 खोलें",
        "यहाँ फ़िल्म नहीं चल सकी। विवरण पढ़ें या MP4 फ़ाइल खोलें।",
        (
            "बंदरगाह पर अब्दुलमजीद अल शरैम पूछते हैं कि 20 सऊदी रियाल की पंप सील की असली लागत कितनी हो सकती है।",
            "घड़ी दो घंटे आगे बढ़ती है। 30,000 रियाल प्रति घंटे की दर से इस उदाहरण में कुल लागत 60,000 रियाल होती है।",
            "आपूर्ति का एक रास्ता बंद होता है और दूसरा दिखाई देता है। समय पर डिलीवरी के लिए भंडार, उत्पादन क्षमता और आपूर्ति में लगने वाला समय जाँचें।",
            "अब्दुलमजीद अल शरैम, खरीद और रणनीतिक सोर्सिंग। ss-sphere.com",
        ),
    ),
    "ja": Copy(
        "動画を見る", "供給リスク · 英語の無音動画",
        "代替の調達先を確保すべきときは？",
        "ポンプのシールは1個20サウジリヤル。この例では、生産が1時間止まると3万リヤルの損失が生じます。代替の仕入先は部品を間に合わせられるでしょうか。",
        "停止コストを試算する（英語）", "日本語の解説を読む", "MP4を開く",
        "動画を再生できません。解説を読むか、MP4ファイルを開いてください。",
        (
            "港を背景に、Abdulmajeed Al Sheraim が20サウジリヤルのポンプ用シールの実質的なコストを問いかけます。",
            "時計が2時間進みます。1時間あたり3万リヤルと仮定すると、停止コストは6万リヤルです。",
            "供給経路が途絶え、別の経路が現れます。代替の仕入先の在庫、生産能力、納期を確認しましょう。",
            "Abdulmajeed Al Sheraim、購買・戦略的調達。ss-sphere.com",
        ),
    ),
}

# Short, native subtitles for the English cut. Preserve the diagram and figures.
SUBTITLES = {
    "de": ("Was kostet eine Dichtung für 20 SAR wirklich?",
           "Zwei Stunden Stillstand zu je 30.000 SAR kosten 60.000 SAR.",
           "Kann der Ersatzlieferant rechtzeitig liefern?",
           "Bestand, Kapazität und Lieferzeit prüfen.",
           "Abdulmajeed Al Sheraim · Strategische Beschaffung"),
    "zh-Hans": ("一个 20 里亚尔的密封圈，实际代价有多高？",
                "停工两小时，每小时损失 30,000 里亚尔，合计 60,000 里亚尔。",
                "备用供应商能及时交货吗？",
                "核实库存、产能和交货时间。",
                "Abdulmajeed Al Sheraim · 采购与战略寻源"),
    "es": ("¿Cuánto puede costar una junta de 20 SAR?",
           "Dos horas de parada a 30.000 SAR por hora suman 60.000 SAR.",
           "¿Llegaría el repuesto a tiempo?",
           "Compruebe existencias, capacidad y plazos.",
           "Abdulmajeed Al Sheraim · Compras estratégicas"),
    "fr": ("Quel est le coût réel d’un joint à 20 SAR ?",
           "Deux heures d’arrêt à 30 000 SAR de l’heure coûtent 60 000 SAR.",
           "Le fournisseur peut-il livrer à temps ?",
           "Vérifiez le stock, la capacité et les délais.",
           "Abdulmajeed Al Sheraim · Achats stratégiques"),
    "pt-BR": ("Quanto pode custar uma vedação de 20 SAR?",
              "Duas horas de parada a 30.000 SAR por hora custam 60.000 SAR.",
              "O fornecedor entregaria a tempo?",
              "Confira o estoque, a capacidade e o prazo.",
              "Abdulmajeed Al Sheraim · Compras estratégicas"),
    "hi": ("20 रियाल की सील की असली लागत कितनी है?",
           "30,000 रियाल प्रति घंटे की दर से दो घंटे की लागत 60,000 रियाल है।",
           "क्या दूसरा आपूर्तिकर्ता समय पर पहुँचा पाएगा?",
           "भंडार, क्षमता और आपूर्ति का समय जाँचें।",
           "अब्दुलमजीद अल शरैम · खरीद और रणनीतिक सोर्सिंग"),
    "ja": ("20リヤルのシールの実質的なコストは？",
           "1時間3万リヤルで2時間停止すると、損失は6万リヤルです。",
           "代替の仕入先は間に合うでしょうか。",
           "在庫、生産能力、納期を確認しましょう。",
           "Abdulmajeed Al Sheraim · 購買と戦略的調達"),
}

# Playback controls are named independently of the on-screen film language.
class Controls(NamedTuple):
    play: str
    pause: str
    replay: str
    position: str
    expand: str
    shrink: str
    cc: str
    waiting: str


LABELS = {
    "en": Controls("Play", "Pause", "Replay", "Video position", "Full screen", "Exit full screen", "Subtitles", "Loading film…"),
    "ar": Controls("تشغيل", "إيقاف مؤقت", "إعادة التشغيل", "موضع التشغيل", "ملء الشاشة", "الخروج من ملء الشاشة", "الترجمة", "جارٍ تحميل الفيلم…"),
    "de": Controls("Abspielen", "Pause", "Erneut abspielen", "Wiedergabeposition", "Vollbild", "Vollbild beenden", "Untertitel", "Film wird geladen…"),
    "zh-Hans": Controls("播放", "暂停", "重播", "播放进度", "全屏", "退出全屏", "字幕", "正在加载短片…"),
    "es": Controls("Reproducir", "Pausar", "Volver a reproducir", "Posición del vídeo", "Pantalla completa", "Salir de pantalla completa", "Subtítulos", "Cargando vídeo…"),
    "fr": Controls("Lecture", "Pause", "Revoir", "Position de lecture", "Plein écran", "Quitter le plein écran", "Sous-titres", "Chargement du film…"),
    "pt-BR": Controls("Reproduzir", "Pausar", "Reproduzir novamente", "Posição do vídeo", "Tela cheia", "Sair da tela cheia", "Legendas", "Carregando vídeo…"),
    "hi": Controls("चलाएँ", "रोकें", "फिर से चलाएँ", "वीडियो में स्थान", "पूरी स्क्रीन", "पूरी स्क्रीन से बाहर आएँ", "उपशीर्षक", "फ़िल्म लोड हो रही है…"),
    "ja": Controls("再生", "一時停止", "もう一度再生", "再生位置", "全画面表示", "全画面表示を終了", "字幕", "動画を読み込み中…"),
}
