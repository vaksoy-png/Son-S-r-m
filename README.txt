GÜVENLİ SINAV SİSTEMİ - RENDER KURULUM

Render Environment Variables:
ADMIN_KEY=admin giriş şifreniz
SECRET_KEY=rastgele uzun bir metin
RESULT_EMAIL_TO=volkanaksoy@trakya.edu.tr
RESEND_API_KEY=Resend panelinden aldığınız API key
RESEND_FROM=Sınav Sistemi <onboarding@resend.dev>
Not: Resend test gönderimleri için onboarding@resend.dev kullanılabilir. Kendi domaininizi doğruladıktan sonra kendi gönderen adresinizi yazabilirsiniz.

Render Start Command:
gunicorn app:app

Build Command:
pip install -r requirements.txt

Özellikler:
- Admin login ekranı: /admin
- URL ile key yazmadan güvenli admin oturumu
- Öğrenci okul numarasına göre tekrar sınava girme engeli
- Admin panelinden tek öğrenciye tekrar hak verme
- CSV sonuç kaydı
- PDF sonuç raporu
- Sonuçları Resend API ile mail olarak gönderme

Not: Render ücretsiz planında dosya sistemi kalıcı olmayabilir. Kalıcı arşiv için ücretli disk veya harici veritabanı gerekir. Mail gönderimi bu nedenle özellikle önemlidir.


V3 Güncelleme:
- Her soruda radio button isimleri düzeltildi; artık her soru için yalnızca tek seçenek işaretlenir.
- Öğrenci her soruda Cevabımı Onayla butonuna basmadan ileri geçemez.
- Onaylanan cevap kilitlenir; gerekirse Cevabı Değiştir ile açılıp yeniden onaylanır.
- Süre bitince seçilmiş cevaplar otomatik gönderilir; boş kalanlar yanlış sayılır.


V4 Güncelleme:
- Sadece mail gönderme altyapısı değiştirildi: SMTP yerine Resend API kullanılır.
- Sınav akışı, admin paneli, tekrar giriş engeli, CSV/PDF sonuç kayıtları ve arayüz değiştirilmedi.
- Render ücretsiz plandaki SMTP port engeline takılmamak için RESEND_API_KEY kullanılır.
