import os, csv, json, secrets, base64
from datetime import datetime
import requests
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash, send_from_directory, abort
from fpdf import FPDF

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', secrets.token_hex(32))

ADMIN_KEY = os.environ.get('ADMIN_KEY', 'admin123')
RESULT_EMAIL_TO = os.environ.get('RESULT_EMAIL_TO', '')
RESEND_API_KEY = os.environ.get('RESEND_API_KEY', '')
RESEND_FROM = os.environ.get('RESEND_FROM', 'Sınav Sistemi <onboarding@resend.dev>')

RESULT_DIR = os.path.join(os.path.dirname(__file__), 'results')
os.makedirs(RESULT_DIR, exist_ok=True)
CSV_PATH = os.path.join(RESULT_DIR, 'sonuclar.csv')
ATTEMPTS_PATH = os.path.join(RESULT_DIR, 'attempts.json')

QUESTIONS = [
{"q":"The golden tamarins have long been to use vocal signals for intraspecific communication. ……………, they pay great attention for vocalization in individual interactions.","opts":["in other words","however","but","in case","in contrast"],"ans":"A"},
{"q":"The sample size was relatively small; ………………….., the results showed a statistically significant difference between the groups.","opts":["although","nevertheless","or","similarly","because"],"ans":"B"},
{"q":"The virus has a high mutation rate; ………….., the vaccine is still effective against all known strains.","opts":["despite","nevertheless","in any case","but","on the contrary"],"ans":"E"},
{"q":"The drug efficiently inhibits the enzyme’s active site; …………….., it does not prevent the protein from binding to its receptor.","opts":["although","or","because","all the best","however"],"ans":"E"},
{"q":"Photosynthesis requires light energy; ______, chlorophyll absorbs photons to initiate the reaction.","opts":["however","therefore","for example","otherwise","in other words"],"ans":"B"},
{"q":"Some bacteria can survive extreme conditions; ______, Deinococcus radiodurans can withstand high radiation levels.","opts":["for instance","nevertheless","thus","otherwise","in conclusion"],"ans":"A"},
{"q":"The enzyme activity decreased significantly; ______, the temperature exceeded the optimal range.","opts":["in other words","because of this","however","for example","similarly"],"ans":"B"},
{"q":"The organism is not capable of aerobic respiration; ______, it relies on anaerobic pathways.","opts":["for example","otherwise","therefore","in contrast","likewise"],"ans":"C"},
{"q":"Many plants exhibit phototropism; ______, they grow toward light sources.","opts":["in other words","however","nevertheless","else","similarly"],"ans":"A"},
{"q":"The mutation did not affect protein function; ______, the phenotype remained unchanged.","opts":["for instance","consequently","in contrast","on the other hand","namely"],"ans":"B"},
{"q":"Some species migrate long distances; ______, others remain in the same habitat year-round.","opts":["therefore","similarly","in contrast","as a result","thus"],"ans":"C"},
{"q":"The experiment failed to produce consistent results; ______, further trials are necessary.","opts":["otherwise","thus","for example","in other words","meanwhile"],"ans":"B"},
{"q":"The cell membrane is selectively permeable; ______, it allows certain molecules to pass while blocking others.","opts":["however","that is","otherwise","for instance","nevertheless"],"ans":"B"},
{"q":"______, gene expression is regulated at multiple levels including transcription and translation.","opts":["In conclusion","For example","However","Otherwise","In contrast"],"ans":"A"},
{"q":"The pH level dropped significantly; therefore, ______.","opts":["the enzyme denatured","the enzyme remained stable","the reaction slowed due to lack of substrate","the temperature increased","the DNA replicated faster"],"ans":"A"},
{"q":"The species has a very narrow ecological niche; however, ______.","opts":["it can survive in a wide range of environments","it is highly specialized","it reproduces rapidly","it is unaffected by environmental changes","it does not require resources"],"ans":"B"},
{"q":"The sample size was too small; consequently, ______.","opts":["the results are statistically unreliable","the experiment was repeated successfully","the hypothesis was confirmed","the data showed strong significance","the variables were controlled"],"ans":"A"},
{"q":"The protein structure was altered; in other words, ______.","opts":["its function changed","it remained identical","no mutation occurred","it was not synthesized","it degraded immediately"],"ans":"A"},
{"q":"The organism lacks mitochondria; thus, ______.","opts":["it contains chloroplasts","it produces ATP efficiently","it relies on aerobic respiration","it has high energy output","it cannot perform oxidative phosphorylation"],"ans":"E"},
{"q":"The temperature increased beyond tolerance limits; otherwise, ______.","opts":["the cells divided","the organism died","the enzyme denatured","the organism would survive","the metabolism accelerated"],"ans":"D"},
{"q":"The gene mutation is harmful; nevertheless, ______.","opts":["it improves survival","it is always eliminated","it may persist in the population","it prevents reproduction","it has no effect"],"ans":"C"},
{"q":"The cells were exposed to a toxin; as a result, ______.","opts":["cell death increased","cell growth accelerated","DNA replication improved","enzyme activity stabilized","metabolism decreased"],"ans":"A"},
{"q":"The animal exhibits camouflage; for example, ______.","opts":["it blends into its surroundings","it produces toxins","it migrates seasonally","it changes its diet","it reproduces rapidly"],"ans":"A"},
{"q":"The experiment was carefully controlled; in conclusion, ______.","opts":["the data are inconsistent","the results are reliable","the hypothesis was rejected","the variables were ignored","the outcome is uncertain"],"ans":"B"},
{"q":"______ the temperature drops below 0°C, enzymatic activity slows dramatically.","opts":["Although","When","Because","Unless","So that"],"ans":"B"},
{"q":"The cells increased ATP production ______ oxygen became available.","opts":["although","as soon as","because","unless","whereas"],"ans":"B"},
{"q":"______ the experiment was carefully controlled, the results were still inconsistent.","opts":["Because","When","As soon as","So that","Although"],"ans":"E"},
{"q":"Bacteria reproduce rapidly ______ sufficient nutrients are present.","opts":["whenever","unless","although","so that","whereas"],"ans":"A"},
{"q":"The researcher repeated the experiment ______ verify the initial findings.","opts":["because","when","although","in order to","unless"],"ans":"D"},
{"q":"______ the mutation affects a critical gene, the organism may not survive.","opts":["If","Although","When","Because","So that"],"ans":"A"},
{"q":"The plant grows toward the light ______ it can maximize photosynthesis.","opts":["although","because","so that","unless","whereas"],"ans":"C"},
{"q":"______ the cells were exposed to toxins, they initiated apoptosis.","opts":["While","Because","As soon as","Unless","So that"],"ans":"C"},
{"q":"The organism behaves differently ______ environmental conditions change.","opts":["although","whenever","because","unless","whereas"],"ans":"B"},
{"q":"The scientist observed the samples ______ the reaction was complete.","opts":["although","unless","because","so that","until"],"ans":"E"},
{"q":"When the pH decreases significantly, ______.","opts":["cells divide faster","DNA replication increases","temperature remains constant","ATP production stops completely","enzyme activity may decline"],"ans":"E"},
{"q":"Because the organism lacks chlorophyll, ______.","opts":["it increases oxygen production","it produces glucose efficiently","it absorbs sunlight","it cannot perform photosynthesis","it stores starch"],"ans":"D"},
{"q":"Although the sample size was limited, ______.","opts":["the results provide useful insights","the experiment failed completely","the data were discarded","no conclusions were drawn","the variables were uncontrolled"],"ans":"A"},
{"q":"If the temperature rises above optimal levels, ______.","opts":["proteins may denature","enzyme activity always increases","cells function normally","DNA remains unaffected","metabolism stops immediately"],"ans":"A"},
{"q":"The cells divide rapidly so that ______.","opts":["energy production stops","mutations are eliminated","tissue growth can occur","enzymes degrade","oxygen levels decrease"],"ans":"C"},
{"q":"As soon as the signal molecule binds to the receptor, ______.","opts":["a cellular response is triggered","the cell dies","DNA replication stops","metabolism decreases","proteins degrade"],"ans":"A"},
]

LETTERS = ['A','B','C','D','E']

def load_attempts():
    if os.path.exists(ATTEMPTS_PATH):
        try:
            with open(ATTEMPTS_PATH, 'r', encoding='utf-8') as f: return json.load(f)
        except Exception: return {}
    return {}

def save_attempts(data):
    with open(ATTEMPTS_PATH, 'w', encoding='utf-8') as f: json.dump(data, f, ensure_ascii=False, indent=2)

def student_key(number):
    return ''.join(ch for ch in (number or '').strip().lower() if ch.isalnum())

def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get('admin_logged_in'):
            return redirect(url_for('admin_login'))
        return fn(*args, **kwargs)
    return wrapper

def create_pdf(result, answers, path):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font('Helvetica', 'B', 16)
    pdf.cell(0, 10, 'Mesleki Ingilizce II Sinav Sonucu', ln=True, align='C')
    pdf.set_font('Helvetica', '', 11)
    rows = [
        ('Ad Soyad', result['name']), ('Okul No', result['number']), ('Tarih', result['time']),
        ('Dogru', str(result['correct'])), ('Yanlis', str(result['wrong'])), ('Puan', f"{result['score']:.2f}")]
    for k,v in rows:
        pdf.cell(45, 8, k, border=1); pdf.cell(0, 8, str(v), border=1, ln=True)
    pdf.ln(6)
    pdf.set_font('Helvetica', 'B', 10)
    pdf.cell(20, 8, 'Soru', border=1); pdf.cell(40, 8, 'Cevap', border=1); pdf.cell(40, 8, 'Dogru', border=1); pdf.cell(0, 8, 'Durum', border=1, ln=True)
    pdf.set_font('Helvetica', '', 10)
    for i, q in enumerate(QUESTIONS, 1):
        a = answers.get(str(i), '')
        ok = 'Dogru' if a == q['ans'] else 'Yanlis'
        pdf.cell(20, 8, str(i), border=1); pdf.cell(40, 8, a, border=1); pdf.cell(40, 8, q['ans'], border=1); pdf.cell(0, 8, ok, border=1, ln=True)
    pdf.output(path)

def send_email(subject, body, attachments):
    """Send result email via Resend API.

    Only the sending mechanism was changed from SMTP to Resend API.
    Exam flow, admin panel, CSV/PDF creation, and repeat-attempt control remain unchanged.
    """
    if not (RESEND_API_KEY and RESULT_EMAIL_TO):
        return False, 'RESEND_API_KEY/RESULT_EMAIL_TO eksik.'

    payload = {
        'from': RESEND_FROM,
        'to': [RESULT_EMAIL_TO],
        'subject': subject,
        'text': body,
    }

    resend_attachments = []
    for path in attachments:
        if os.path.exists(path):
            with open(path, 'rb') as f:
                encoded = base64.b64encode(f.read()).decode('utf-8')
            resend_attachments.append({
                'filename': os.path.basename(path),
                'content': encoded,
            })
    if resend_attachments:
        payload['attachments'] = resend_attachments

    try:
        response = requests.post(
            'https://api.resend.com/emails',
            headers={
                'Authorization': f'Bearer {RESEND_API_KEY}',
                'Content-Type': 'application/json',
            },
            json=payload,
            timeout=30,
        )
        if response.status_code in (200, 201, 202):
            return True, 'Mail gönderildi.'
        return False, f'Resend API hatası ({response.status_code}): {response.text}'
    except Exception as e:
        return False, str(e)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/start', methods=['POST'])
def start():
    name = request.form.get('name','').strip()
    number = request.form.get('number','').strip()
    duration = int(request.form.get('duration','40') or 40)
    if not name or not number:
        flash('Ad soyad ve okul numarası zorunludur.')
        return redirect(url_for('index'))
    attempts = load_attempts()
    sk = student_key(number)
    if sk in attempts:
        return render_template('blocked.html', name=name, number=number, attempt=attempts[sk])
    session['student'] = {'name': name, 'number': number, 'duration': duration, 'start_time': datetime.now().isoformat()}
    return render_template('exam.html', questions=QUESTIONS, letters=LETTERS, duration=duration)

@app.route('/submit', methods=['POST'])
def submit():
    student = session.get('student')
    if not student:
        return redirect(url_for('index'))
    answers = {str(i): request.form.get(f'q{i}', '') for i in range(1, len(QUESTIONS)+1)}
    force_submit = request.form.get('force_submit') == '1'
    if (not force_submit) and any(not answers[str(i)] for i in range(1, len(QUESTIONS)+1)):
        flash('Tüm sorular yanıtlanmalı ve onaylanmalıdır.')
        return render_template('exam.html', questions=QUESTIONS, letters=LETTERS, duration=student.get('duration',40), answers=answers)
    correct = sum(1 for i,q in enumerate(QUESTIONS,1) if answers[str(i)] == q['ans'])
    wrong = len(QUESTIONS) - correct
    score = correct * 100 / len(QUESTIONS)
    now = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
    safe_no = student_key(student['number']) or 'ogrenci'
    pdf_path = os.path.join(RESULT_DIR, f"sonuc_{safe_no}_{now}.pdf")
    result = {'name': student['name'], 'number': student['number'], 'time': now, 'correct': correct, 'wrong': wrong, 'score': score}
    create_pdf(result, answers, pdf_path)
    new_csv = not os.path.exists(CSV_PATH)
    with open(CSV_PATH, 'a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        if new_csv: writer.writerow(['Tarih','Ad Soyad','Okul No','Dogru','Yanlis','Puan'])
        writer.writerow([now, student['name'], student['number'], correct, wrong, f'{score:.2f}'])
    attempts = load_attempts(); attempts[student_key(student['number'])] = result; save_attempts(attempts)
    ok, mail_msg = send_email(f"Sınav sonucu - {student['name']} - {student['number']}",
                              f"{student['name']} ({student['number']}) sınavı tamamladı. Puan: {score:.2f}", [pdf_path, CSV_PATH])
    session.pop('student', None)
    return render_template('result.html', result=result, mail_ok=ok, mail_msg=mail_msg)

@app.route('/admin', methods=['GET','POST'])
def admin_login():
    if request.method == 'POST':
        if request.form.get('admin_key') == ADMIN_KEY:
            session['admin_logged_in'] = True
            return redirect(url_for('admin_panel'))
        flash('Admin şifresi hatalı.')
    return render_template('admin_login.html')

@app.route('/admin/panel')
@admin_required
def admin_panel():
    attempts = load_attempts()
    return render_template('admin_panel.html', attempts=attempts, result_email=RESULT_EMAIL_TO)

@app.route('/admin/download/<filename>')
@admin_required
def download_result(filename):
    if filename not in ('sonuclar.csv','attempts.json'):
        abort(404)
    return send_from_directory(RESULT_DIR, filename, as_attachment=True)

@app.route('/admin/reset_attempt', methods=['POST'])
@admin_required
def reset_attempt():
    number = request.form.get('number','')
    attempts = load_attempts(); attempts.pop(student_key(number), None); save_attempts(attempts)
    flash('Öğrenci tekrar giriş hakkı sıfırlandı.')
    return redirect(url_for('admin_panel'))

@app.route('/admin/logout')
def admin_logout():
    session.pop('admin_logged_in', None)
    return redirect(url_for('admin_login'))

if __name__ == '__main__':
    app.run(debug=True)
