import sys
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, 
    QFrame, QPushButton, QLineEdit, QComboBox, 
    QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox
)
from PyQt5.QtCore import QRegularExpression
from PyQt5.QtGui import QRegularExpressionValidator

# Not: depo_sistem.py dosyanızın aynı klasörde olduğundan emin olun.
try:
    from depo_sistem import Urun, Siparis, urunler, siparisler, kaydet, yukle
except ImportError:
    QMessageBox.critical(None, "Hata", "depo_sistem.py dosyası bulunamadı!")
    sys.exit()

STYLE = """
QWidget {
    background-color: #1e293b;
    color: white;
    font-family: 'Segoe UI', sans-serif;
}
QFrame {
    background-color: #334155;
    border-radius: 12px;
}
QPushButton {
    background-color: #3b82f6;
    padding: 10px;
    border-radius: 8px;
    color: white;
    font-weight: bold;
    border: none;
}
QPushButton:hover {
    background-color: #2563eb;
}
QLineEdit, QComboBox {
    background-color: #0f172a;
    padding: 8px;
    border-radius: 6px;
    color: white;
    border: 1px solid #475569;
}
QTableWidget {
    background-color: #0f172a;
    gridline-color: #334155;
    color: white;
    border: none;
}
QHeaderView::section {
    background-color: #334155;
    color: white;
    padding: 8px;
    border: none;
    font-weight: bold;
}
"""

class SiparisListePaneli(QWidget):
    def __init__(self, ana_pencere):
        super().__init__()
        self.ana_pencere = ana_pencere
        self.setWindowTitle("Sipariş Kayıtları")
        self.resize(600, 450)
        self.setStyleSheet(STYLE)

        layout = QVBoxLayout()
        self.tablo = QTableWidget()
        self.tablo.setColumnCount(3)
        self.tablo.setHorizontalHeaderLabels(["Sipariş ID", "Ürün Adı", "Adet"])
        self.tablo.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        layout.addWidget(self.tablo)

        self.btn_sil = QPushButton("SİPARİŞİ SİL VE STOĞU İADE ET")
        self.btn_sil.setStyleSheet("background-color: #ef4444;")
        self.btn_sil.clicked.connect(self.siparis_sil_onayli)
        layout.addWidget(self.btn_sil)

        self.setLayout(layout)
        self.yenile()

    def yenile(self):
        self.tablo.setRowCount(len(siparisler))
        for i, s in enumerate(siparisler):
            self.tablo.setItem(i, 0, QTableWidgetItem(str(s.siparis_id)))
            self.tablo.setItem(i, 1, QTableWidgetItem(str(s.urun_ad)))
            self.tablo.setItem(i, 2, QTableWidgetItem(str(s.adet)))

    def siparis_sil_onayli(self):
        row = self.tablo.currentRow()
        if row == -1:
            QMessageBox.warning(self, "Hata", "Lütfen bir sipariş seçin!")
            return

        onay = QMessageBox.question(self, "Silme Onayı", "Siparişi silmek istiyor musunuz?", 
                                   QMessageBox.Yes | QMessageBox.No)

        if onay == QMessageBox.Yes:
            siparis = siparisler.pop(row)
            # Stok iadesi için ürünü ID ile bul
            urun = next((u for u in urunler if str(u.urun_id) == str(siparis.urun_id)), None)
            if urun:
                urun.stok += int(siparis.adet)

            kaydet()
            self.yenile()
            self.ana_pencere.tablo_guncelle()
            QMessageBox.information(self, "Bilgi", "Sipariş silindi ve stok iade edildi.")

class StokApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Stok Paneli")
        self.resize(1100, 750)
        self.setStyleSheet(STYLE)

        self.rakam_val = QRegularExpressionValidator(QRegularExpression("^[0-9]*$"))

        main_v = QVBoxLayout()
        self.tablo = QTableWidget()
        self.tablo.setColumnCount(6)
        self.tablo.setHorizontalHeaderLabels(["Ürün ID", "Ürün Adı", "Stok", "Fiyat", "Durum", "KDV (%20)"])
        self.tablo.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        main_v.addWidget(self.tablo)

        alt_h = QHBoxLayout()
        
        # Sol Panel (Ürün İşlemleri)
        sol = QFrame()
        sol_l = QVBoxLayout()
        self.in_id = QLineEdit(); self.in_id.setPlaceholderText("Ürün ID (Min 3 Rakam)"); self.in_id.setValidator(self.rakam_val)
        self.in_ad = QLineEdit(); self.in_ad.setPlaceholderText("Ürün Adı"); self.in_ad.textChanged.connect(self.buyuk_harf_yap)
        self.in_stok = QLineEdit(); self.in_stok.setPlaceholderText("Stok"); self.in_stok.setValidator(self.rakam_val)
        self.in_fiyat = QLineEdit(); self.in_fiyat.setPlaceholderText("Fiyat (Örn: 100)")
        
        btn_ekle = QPushButton("Ürün Ekle"); btn_ekle.clicked.connect(self.urun_ekle)
        btn_guncelle = QPushButton("Ürün Güncelle"); btn_guncelle.clicked.connect(self.urun_guncelle)
        btn_sil = QPushButton("Ürün Sil"); btn_sil.clicked.connect(self.urun_sil)

        for w in [self.in_id, self.in_ad, self.in_stok, self.in_fiyat, btn_ekle, btn_guncelle, btn_sil]:
            sol_l.addWidget(w)
        sol.setLayout(sol_l)

        # Sağ Panel (Sipariş İşlemleri)
        sag = QFrame()
        sag_l = QVBoxLayout()
        self.combo = QComboBox()
        self.in_adet = QLineEdit(); self.in_adet.setPlaceholderText("Sipariş Adedi"); self.in_adet.setValidator(self.rakam_val)
        btn_kaydet = QPushButton("Sipariş Kaydet"); btn_kaydet.clicked.connect(self.siparis_ver)
        btn_liste = QPushButton("Sipariş Listesi"); btn_liste.clicked.connect(self.liste_ac)

        for w in [self.combo, self.in_adet, btn_kaydet, btn_liste]:
            sag_l.addWidget(w)
        sag.setLayout(sag_l)

        alt_h.addWidget(sol)
        alt_h.addWidget(sag)
        main_v.addLayout(alt_h)
        self.setLayout(main_v)

        yukle()
        self.tablo_guncelle()

    def buyuk_harf_yap(self):
        text = self.in_ad.text()
        self.in_ad.blockSignals(True)
        self.in_ad.setText(text.upper())
        self.in_ad.blockSignals(False)

    def tablo_guncelle(self):
        self.tablo.setRowCount(len(urunler))
        self.combo.clear()
        for i, u in enumerate(urunler):
            self.tablo.setItem(i, 0, QTableWidgetItem(str(u.urun_id)))
            self.tablo.setItem(i, 1, QTableWidgetItem(str(u.ad)))
            self.tablo.setItem(i, 2, QTableWidgetItem(str(u.stok)))
            self.tablo.setItem(i, 3, QTableWidgetItem(f"{u.fiyat} ₺"))
            
            durum = "✔" if int(u.stok) > 30 else ("⚠" if int(u.stok) > 10 else "❌")
            self.tablo.setItem(i, 4, QTableWidgetItem(durum))

            try:
                f_temiz = str(u.fiyat).replace("₺", "").replace(",", ".").strip()
                kdv = float(f_temiz) * 0.20
                self.tablo.setItem(i, 5, QTableWidgetItem(f"{kdv:.2f} ₺"))
            except:
                self.tablo.setItem(i, 5, QTableWidgetItem("Hata"))
            
            self.combo.addItem(u.ad)

    def urun_ekle(self):
        u_id, ad, stok, fiyat = self.in_id.text(), self.in_ad.text(), self.in_stok.text(), self.in_fiyat.text()
        if not all([u_id, ad, stok, fiyat]) or len(u_id) < 3 or stok == "0":
            QMessageBox.warning(self, "Hata", "Geçersiz giriş!")
            return
        
        if any(str(u.urun_id) == u_id or u.ad == ad for u in urunler):
            QMessageBox.warning(self, "Hata", "Ürün zaten mevcut!")
            return

        urunler.append(Urun(u_id, ad, int(stok), fiyat))
        kaydet(); self.tablo_guncelle()
        for field in [self.in_id, self.in_ad, self.in_stok, self.in_fiyat]: field.clear()

    def urun_guncelle(self):
        row = self.tablo.currentRow()
        if row == -1:
            QMessageBox.warning(self, "Hata", "Ürün seçin!")
            return
        stok, fiyat = self.in_stok.text(), self.in_fiyat.text()
        if stok and fiyat:
            urunler[row].stok = int(stok)
            urunler[row].fiyat = fiyat
            kaydet(); self.tablo_guncelle()
            self.in_stok.clear(); self.in_fiyat.clear()

    def urun_sil(self):
        row = self.tablo.currentRow()
        if row != -1 and QMessageBox.question(self, "Onay", "Silinsin mi?", QMessageBox.Yes|QMessageBox.No) == QMessageBox.Yes:
            urunler.pop(row); kaydet(); self.tablo_guncelle()

    def siparis_ver(self):
        adet = self.in_adet.text()
        idx = self.combo.currentIndex()
        if not adet or adet == "0" or idx == -1: return

        secili_urun = urunler[idx]
        if secili_urun.stok < int(adet):
            QMessageBox.warning(self, "Hata", "Yetersiz stok!")
            return

        secili_urun.stok -= int(adet)
        siparisler.append(Siparis(len(siparisler)+1, secili_urun.urun_id, secili_urun.ad, int(adet)))
        kaydet(); self.tablo_guncelle(); self.in_adet.clear()
        QMessageBox.information(self, "Bilgi", "Sipariş kaydedildi.")

    def liste_ac(self):
        self.siparis_pencere = SiparisListePaneli(self)
        self.siparis_pencere.show()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = StokApp()
    window.show()
    sys.exit(app.exec_())