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

header = values[4]  
data = values[5:]   
df = pd.DataFrame(data, columns=header)

# --- XỬ LÝ DỮ LIỆU ---
numeric_cols = ["Chuyên Cần", "Điểm cộng"]
for col in numeric_cols:
    df[col] = pd.to_numeric(df[col], errors="coerce")


df["Điểm cuối kỳ"] = round(df["Chuyên Cần"] * 0.7 + df["Điểm cộng"] * 0.3, 2)


df["Xếp hạng"] = df["Điểm cuối kỳ"].rank(ascending=False, method="min").astype(int)


df_sorted = df.sort_values(by=["Điểm cuối kỳ", "Họ và tên"], ascending=[False, True])


df_out = df_sorted[[
    "STT", "Mã sinh viên", "Họ và tên", "Lớp", 
    "Chuyên Cần", "Điểm cộng", "Điểm cuối kỳ", "Xếp hạng"
]]

print("✅ Bảng xếp hạng cá nhân:")
print(df_out)


sheet_name = "Xếp hạng cá nhân"

try:
    new_ws = sheet.worksheet(sheet_name)
    new_ws.clear()
except gspread.exceptions.WorksheetNotFound:
    new_ws = sheet.add_worksheet(title=sheet_name, rows=str(len(df_out)+10), cols="10")


new_ws.update([df_out.columns.values.tolist()] + df_out.values.tolist())

print(f"✅ Đã tạo/ghi thành công bảng xếp hạng đồng hạng vào sheet '{sheet_name}'!")

