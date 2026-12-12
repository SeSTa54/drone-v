"""Üretici itki tablosu ayrıştırıcıları (mimari doküman Problem 1, Aşama 1B).

Her kaynak modülü (tmotor, hobbywing, sunnysky, uiuc, apc) ham sayfa/PDF/veri dosyasını okuyup
`veri/ham/<itki_id>.json` biçiminde (bkz. dronev/katsayi.py) sözlük listesi döndürür:
    ayristir(yol: Path, kaynak_url: str) -> list[dict]
Ham kaynak dosyaları `veri/ham/kaynak/<kaynak>/` altında saklanır (yalnız tablo içeren metin/HTML/CSV;
PDF ise metne çevrilmiş hali), böylece katsayılar ağ olmadan bayt bayt yeniden üretilir.
"""
