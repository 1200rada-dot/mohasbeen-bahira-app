import sys, os, sqlite3, hashlib
from PySide6 import QtWidgets

DB_PATH = os.path.join(os.path.dirname(__file__), "accounting.db")

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    db = get_db()
    cur = db.cursor()
    cur.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, username TEXT UNIQUE, password_hash TEXT)")
    cur.execute("CREATE TABLE IF NOT EXISTS coa (id INTEGER PRIMARY KEY, account_id TEXT UNIQUE, name TEXT, type TEXT)")
    cur.execute("CREATE TABLE IF NOT EXISTS journal_entries (id INTEGER PRIMARY KEY, entry_no TEXT, date TEXT, narrative TEXT)")
    cur.execute("CREATE TABLE IF NOT EXISTS journal_lines (id INTEGER PRIMARY KEY, journal_id INTEGER, account_id TEXT, debit REAL, credit REAL)")
    db.commit()
    cur = db.execute('SELECT COUNT(*) as c FROM users')
    if cur.fetchone()['c']==0:
        db.execute('INSERT INTO users (username,password_hash) VALUES (?,?)', ('admin', hashlib.sha256(b'admin123').hexdigest()))
        db.commit()
    db.close()

class LoginDialog(QtWidgets.QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('تسجيل الدخول')
        self.setLayout(QtWidgets.QVBoxLayout())
        self.user = QtWidgets.QLineEdit(); self.user.setPlaceholderText('اسم المستخدم')
        self.pw = QtWidgets.QLineEdit(); self.pw.setPlaceholderText('كلمة المرور'); self.pw.setEchoMode(QtWidgets.QLineEdit.Password)
        btn = QtWidgets.QPushButton('دخول'); btn.clicked.connect(self.try_login)
        self.layout().addWidget(self.user); self.layout().addWidget(self.pw); self.layout().addWidget(btn)
        self.result = None
    def try_login(self):
        u = self.user.text().strip(); p = self.pw.text()
        db = get_db(); cur = db.execute('SELECT * FROM users WHERE username=?', (u,)); row = cur.fetchone(); db.close()
        if row and row['password_hash']==hashlib.sha256(p.encode()).hexdigest():
            self.result = {'id': row['id'], 'username': row['username']}; self.accept()
        else:
            QtWidgets.QMessageBox.warning(self, 'خطأ', 'بيانات غير صحيحة')

def main():
    init_db()
    app = QtWidgets.QApplication(sys.argv)
    dlg = LoginDialog()
    if dlg.exec() == QtWidgets.QDialog.Accepted:
        QtWidgets.QMessageBox.information(None, 'نجاح', 'تم تسجيل الدخول كم: ' + dlg.result['username'])
    sys.exit(0)

if __name__ == '__main__':
    main()
