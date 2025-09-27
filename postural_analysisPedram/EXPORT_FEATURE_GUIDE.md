# 💾 راهنمای قابلیت انتخاب مسیر ذخیره فایل Excel

## ✅ قابلیت جدید اضافه شده

دکمه **"💾 Exporter Excel"** حالا پنجره Save Dialog استاندارد ویندوز را باز می‌کند که به شما امکان انتخاب دقیق مسیر و نام فایل را می‌دهد.

## 🔧 نحوه عملکرد

### **دکمه "💾 Exporter Excel"**
- پنجره Save Dialog استاندارد ویندوز باز می‌شود
- می‌توانید هر مسیری را انتخاب کنید (Desktop، Documents، USB، و غیره)
- نام فایل را می‌توانید تغییر دهید
- فرمت‌های مختلف Excel پشتیبانی می‌شود
- **Fallback هوشمند**: اگر مشکلی پیش آید، فایل در Downloads ذخیره می‌شود

## 📋 مراحل استفاده

1. **بارگذاری داده‌ها**: فایل Excel خود را در dashboard بارگذاری کنید
2. **تنظیم شرایط**: شرایط تحلیل خود را پیکربندی کنید
3. **کلیک روی دکمه "💾 Exporter Excel"**
4. **انتخاب مسیر**: پنجره Save Dialog باز می‌شود
5. **انتخاب مسیر و نام فایل**: مسیر دلخواه و نام فایل را انتخاب کنید
6. **کلیک Save**: فایل در مسیر انتخابی ذخیره می‌شود
7. **تأیید ذخیره**: پیام موفقیت نمایش داده می‌شود

## 🎯 پیام‌های وضعیت

- **✅ موفقیت**: "Fichier sauvegardé: [مسیر فایل]"
- **✅ Downloads**: "Fichier sauvegardé dans Downloads: [نام فایل]"
- **⚠️ لغو**: "Sauvegarde annulée par l'utilisateur"
- **❌ خطا**: پیام خطای مربوطه

## 🔧 جزئیات فنی

### فایل‌های تغییر یافته:
- `src/app/callbacks.py`: اضافه شدن توابع file dialog
- `src/ui/dashboard_ui.py`: اضافه شدن ناحیه notification

### توابع جدید:
- `save_excel_with_dialog()`: تابع اصلی با file dialog
- `save_excel_to_downloads()`: تابع جایگزین برای Downloads

### ویژگی‌ها:
- ✅ پشتیبانی از Windows File Dialog
- ✅ Fallback به Downloads folder
- ✅ نام‌گذاری منحصر به فرد فایل‌ها
- ✅ باز شدن خودکار Windows Explorer
- ✅ مدیریت کامل خطاها
- ✅ بازخورد کاربر با notification

## 🐛 عیب‌یابی

اگر پنجره انتخاب فایل باز نمی‌شود:

1. **بررسی Console**: پیام‌های debug را در console بررسی کنید
2. **Fallback**: سیستم خودکار به Downloads folder می‌رود
3. **بررسی Windows Explorer**: فایل باید در Downloads باشد
4. **تست مستقل**: می‌توانید تابع را مستقیماً تست کنید:

```python
from src.app.callbacks import save_excel_with_dialog
result = save_excel_with_dialog('test.xlsx', b'test content')
print(result)
```

## 📝 نکات مهم

- فایل‌ها با فرمت `.xlsx` ذخیره می‌شوند
- در صورت وجود فایل مشابه، شماره اضافه می‌شود
- سیستم با Windows، macOS و Linux سازگار است
- تمام پیام‌ها به فرانسه هستند (مطابق درخواست)

## 🚀 آماده برای استفاده!

قابلیت کاملاً آماده است و می‌توانید آن را استفاده کنید.
