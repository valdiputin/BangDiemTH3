import gspread
import pandas as pd
from google.oauth2.service_account import Credentials

# 🔹 File khóa & phạm vi
SERVICE_ACCOUNT_FILE = r"D:\BangDiemTH3\service_account.json"
SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]

# 🔹 Xác thực
creds = Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE, scopes=SCOPES)
client = gspread.authorize(creds)

# 🔹 Mở Google Sheet gốc
sheet = client.open_by_url(
    "https://docs.google.com/spreadsheets/d/14eC8LLEpwG-1LgY1GSorAxZxDi_ipceZdHoFaAOihiw/edit"
)

worksheet = sheet.worksheet("Theo danh sách")
values = worksheet.get_all_values()

# 🔹 Hàng 5 là tiêu đề (index 4)
header = values[4]
data = values[5:]
df = pd.DataFrame(data, columns=header)

# ===== GHÉP CỘT HỌ (C) + TÊN (D) THÀNH "Họ và tên" =====
# Cột C = index 2, cột D = index 3 (theo thứ tự A=0)
df["Họ và tên"] = df.iloc[:, 2].astype(str).str.strip() + " " + df.iloc[:, 3].astype(str).str.strip()

# --- XỬ LÝ DỮ LIỆU ---
numeric_cols = ["Chuyên Cần", "Điểm cộng"]
for col in numeric_cols:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    else:
        df[col] = 0

# 🔹 Tính điểm cuối kỳ
df["Điểm cuối kỳ"] = round(df["Chuyên Cần"] * 0.7 + df["Điểm cộng"] * 0.3, 2)

# 🔹 Xếp hạng đồng hạng
df["Xếp hạng"] = df["Điểm cuối kỳ"].rank(ascending=False, method="min").astype(int)

# 🔹 Sắp xếp
df_sorted = df.sort_values(by=["Điểm cuối kỳ", "Họ và tên"], ascending=[False, True])

# 🔹 Chọn các cột cần xuất (chỉ lấy nếu có)
cols_out = ["STT", "Mã sinh viên", "Họ và tên", "Lớp", "Chuyên Cần", "Điểm cộng", "Điểm cuối kỳ", "Xếp hạng"]
df_out = pd.DataFrame()
for c in cols_out:
    df_out[c] = df_sorted[c] if c in df_sorted.columns else ""

print("✅ Bảng xếp hạng cá nhân:")
print(df_out.head())

# ===== Ghi ra Sheet mới =====
sheet_name = "Xếp hạng cá nhân"
try:
    new_ws = sheet.worksheet(sheet_name)
    new_ws.clear()
except gspread.exceptions.WorksheetNotFound:
    new_ws = sheet.add_worksheet(title=sheet_name, rows=str(len(df_out) + 10), cols="10")

new_ws.update([df_out.columns.values.tolist()] + df_out.values.tolist())

print(f"✅ Đã ghi thành công bảng xếp hạng vào sheet '{sheet_name}'!")
