import json, os, hashlib

OUT = '/home/user/atyaf-inventory/db-import/used'
os.makedirs(OUT, exist_ok=True)

data = [
    {"title":"عالم بلا خرائط","source":"أحلام أحمد العبدالجبار","cond":"جيدة","cost":0,"price":35,"status":"متاح"},
    {"title":"الرقص مع الحياة","source":"أحلام أحمد العبدالجبار","cond":"جيدة","cost":0,"price":20,"status":"متاح"},
    {"title":"تجليات الذات والآخر","source":"أحلام أحمد العبدالجبار","cond":"جيدة","cost":0,"price":10,"status":"متاح"},
    {"title":"حالة حرجة","source":"أحلام أحمد العبدالجبار","cond":"جيدة","cost":0,"price":15,"status":"متاح"},
    {"title":"بدم بارد","source":"أحلام أحمد العبدالجبار","cond":"جيدة","cost":0,"price":70,"status":"متاح"},
    {"title":"اسمي أحمر","source":"أحلام أحمد العبدالجبار","cond":"جيدة","cost":0,"price":60,"status":"متاح"},
    {"title":"لن يدوم سر","source":"أحلام أحمد العبدالجبار","cond":"جيدة","cost":0,"price":50,"status":"متاح"},
    {"title":"امرأة في الظلام","source":"أحلام أحمد العبدالجبار","cond":"جيدة","cost":0,"price":25,"status":"متاح"},
    {"title":"حكاية القوة الناعمة","source":"أحلام أحمد العبدالجبار","cond":"جيدة","cost":0,"price":35,"status":"متاح"},
    {"title":"جريمة الأخ الصغير","source":"أحلام أحمد العبدالجبار","cond":"جيدة","cost":0,"price":20,"status":"متاح"},
    {"title":"ستيل هارت","source":"أحلام أحمد العبدالجبار","cond":"جيدة","cost":0,"price":80,"status":"متاح"},
    {"title":"إنني أتعفن رعبًا","source":"أحلام أحمد العبدالجبار","cond":"جيدة","cost":0,"price":55,"status":"متاح"},
    {"title":"اكستاسي","source":"أحلام أحمد العبدالجبار","cond":"جيدة","cost":0,"price":45,"status":"متاح"},
    {"title":"أروع أسماء البنين و البنات","source":"راضية الحمادي","cond":"جيدة","cost":0,"price":5,"status":"متاح"},
    {"title":"فن الحياة","source":"راضية الحمادي","cond":"جيدة","cost":0,"price":10,"status":"متاح"},
    {"title":"الغضب نعمة إن","source":"راضية الحمادي","cond":"جيدة","cost":0,"price":5,"status":"متاح"},
    {"title":"الأوقاف و التطوير","source":"راضية الحمادي","cond":"جيدة","cost":0,"price":5,"status":"متاح"},
    {"title":"بردان و عطشان","source":"راضية الحمادي","cond":"جيدة","cost":0,"price":1,"status":"متاح"},
    {"title":"أنا احب ذاتي","source":"راضية الحمادي","cond":"جيدة","cost":0,"price":10,"status":"متاح"},
    {"title":"كويتية في غوانتانامو","source":"راضية الحمادي","cond":"جيدة","cost":0,"price":5,"status":"متاح"},
    {"title":"مقهى الحجرو القهوى","source":"عبدالله البحارنة - يمنى بزرون","cond":"جيدة","cost":0,"price":35,"status":"متاح"},
    {"title":"تلك العتمة الباهرة","source":"غدير الكعيبي","cond":"جيدة","cost":0,"price":30,"status":"متاح"},
    {"title":"جامعة الايجار","source":"غدير الكعيبي","cond":"جيدة","cost":0,"price":30,"status":"متاح"},
    {"title":"نادمة عليك","source":"غدير الكعيبي","cond":"جيدة","cost":0,"price":35,"status":"متاح"},
    {"title":"الحارس في حقل الشوفان","source":"غدير الكعيبي","cond":"جيدة","cost":0,"price":25,"status":"متاح"},
    {"title":"الأمة ازاور","source":"غدير الكعيبي","cond":"جيدة","cost":0,"price":20,"status":"متاح"},
    {"title":"بيت خالتي","source":"غدير الكعيبي","cond":"جيدة","cost":0,"price":40,"status":"متاح"},
    {"title":"أذهب حيث يقودك قلبك","source":"غدير الكعيبي","cond":"جيدة","cost":0,"price":30,"status":"متاح"},
    {"title":"العمات","source":"غدير الكعيبي","cond":"جيدة","cost":0,"price":20,"status":"متاح"},
    {"title":"أبابيل","source":"غدير الكعيبي","cond":"جيدة","cost":0,"price":25,"status":"متاح"},
    {"title":"متجر دالوجوت للأحلام","source":"غدير الكعيبي","cond":"جيدة","cost":0,"price":35,"status":"متاح"},
    {"title":"العنف الأسري","source":"غدير الكعيبي","cond":"جيدة","cost":0,"price":10,"status":"متاح"},
    {"title":"مملكة التراب","source":"غدير الكعيبي","cond":"جيدة","cost":0,"price":10,"status":"مباع"},
    {"title":"حرب الخشخاش","source":"غدير الكعيبي","cond":"جيدة","cost":0,"price":40,"status":"متاح"},
    {"title":"مجرفة الذكريات","source":"غدير الكعيبي","cond":"جيدة","cost":0,"price":40,"status":"متاح"},
    {"title":"القلعة","source":"غدير الكعيبي","cond":"جيدة","cost":0,"price":40,"status":"متاح"},
    {"title":"الطرد","source":"غدير الكعيبي","cond":"جيدة","cost":0,"price":30,"status":"متاح"},
    {"title":"سقف الكفاية","source":"غدير الكعيبي","cond":"جيدة","cost":0,"price":40,"status":"متاح"},
    {"title":"يوشي و الطير","source":"غدير الكعيبي","cond":"جيدة","cost":0,"price":30,"status":"متاح"},
    {"title":"العوسج","source":"غدير الكعيبي","cond":"جيدة","cost":0,"price":35,"status":"متاح"},
    {"title":"قلعة هاول","source":"غدير الكعيبي","cond":"جيدة","cost":0,"price":30,"status":"متاح"},
    {"title":"لربما خيرة","source":"فاطمة السنان","cond":"جيدة","cost":0,"price":89,"status":"متاح"},
    {"title":"أولئك الذين قرروا الحب","source":"فاطمة السنان","cond":"جيدة","cost":0,"price":46,"status":"متاح"},
    {"title":"مكتبتنا الصغيرة في طهران","source":"فاطمة السنان","cond":"جيدة","cost":0,"price":73,"status":"مباع"},
    {"title":"أوراق شمعون السحري","source":"فاطمة السنان","cond":"جيدة","cost":0,"price":72,"status":"متاح"},
]

for i, item in enumerate(data):
    h = hashlib.md5(f"used-{item['title']}-{i}".encode()).hexdigest()[:12]
    doc = {
        'id': f'used_{h}',
        'ts': 1700100000000 + i * 1000,
        **item
    }
    with open(os.path.join(OUT, f"{doc['id']}.json"), 'w', encoding='utf-8') as f:
        json.dump(doc, f, ensure_ascii=False)

print(f"Wrote {len(data)} used book files")
